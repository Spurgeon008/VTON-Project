import asyncio
import json

from groq import Groq

from app.controllers.profile_controller import get_profile
from app.core.config import settings
from app.db.mongodb import get_database
from app.schemas.recommendation_schema import OutfitItem, WeatherRecommendationRequest, WeatherRecommendationResponse
from app.utils.serializers import serialize_mongo_document

COMPONENT_RULES = {
    "top": ["tshirt", "shirt", "jacket", "topwear", "apparel"],
    "bottom": ["pants", "jeans", "trousers", "shorts"],
    "shoes": ["shoes", "sneakers", "footwear"],
    "accessory": ["watch", "hat", "belt", "bag", "accessory"],
}


def _normalize_weather(condition: str) -> str:
    text = condition.lower()
    if any(token in text for token in ["rain", "storm", "drizzle"]):
        return "rainy"
    if any(token in text for token in ["cold", "winter", "snow"]):
        return "cold"
    if any(token in text for token in ["hot", "sunny", "summer"]):
        return "warm"
    if any(token in text for token in ["wind", "breeze"]):
        return "windy"
    return "mild"


async def _fetch_candidates_by_component(temperature: int, weather_tag: str) -> dict[str, list[dict]]:
    database = get_database()

    component_candidates: dict[str, list[dict]] = {}
    for component, category_terms in COMPONENT_RULES.items():
        query = {
            "active": {"$ne": False},
            "in_stock": {"$ne": False},
            "temp_min": {"$lte": temperature},
            "temp_max": {"$gte": temperature},
            "$or": [
                {"weather": weather_tag},
                {"weather": "mild"},
            ],
            "category": {"$in": category_terms},
        }

        cursor = database.products.find(query).sort("rating", -1)
        items = await cursor.to_list(length=12)

        # Fallback for sparse datasets.
        if not items:
            fallback_query = {
                "active": {"$ne": False},
                "in_stock": {"$ne": False},
                "category": {"$in": category_terms},
            }
            fallback_cursor = database.products.find(fallback_query).sort("rating", -1)
            items = await fallback_cursor.to_list(length=8)

        component_candidates[component] = [serialize_mongo_document(item) for item in items]

    return component_candidates


def _pick_index(seed_text: str, length: int) -> int:
    if length <= 0:
        return 0
    # Stable pseudo-random index from request context to vary outfits across conditions.
    return abs(hash(seed_text)) % length


def _deterministic_fallback(
    component_candidates: dict[str, list[dict]],
    location_text: str,
    temperature: int,
    condition: str,
) -> WeatherRecommendationResponse:
    outfit: list[OutfitItem] = []
    all_items = [item for rows in component_candidates.values() for item in rows]

    for component in ["top", "bottom", "shoes", "accessory"]:
        picks = component_candidates.get(component, [])
        if picks:
            idx = _pick_index(f"{location_text}|{temperature}|{condition}|{component}", len(picks))
            chosen = picks[idx]
        else:
            fallback_idx = _pick_index(f"{location_text}|{temperature}|{condition}|fallback|{component}", len(all_items))
            chosen = all_items[fallback_idx] if all_items else None
        if not chosen:
            continue
        outfit.append(
            OutfitItem(
                component=component,
                product_id=chosen.get("_id", ""),
                reason=f"Selected {component} from weather-filtered candidates for {condition} at {temperature}C.",
                product={
                    "_id": chosen.get("_id", ""),
                    "name": chosen.get("name", ""),
                    "image_url": chosen.get("image_url", ""),
                    "price": chosen.get("price", 0),
                    "category": chosen.get("category", ""),
                    "section": chosen.get("section", ""),
                    "color": chosen.get("color", ""),
                },
            )
        )

    return WeatherRecommendationResponse(
        outfit=outfit,
        overall_explanation="Selected one item per required component using weather/location-aware fallback from filtered candidates.",
        source="rule-fallback",
        location_used="",
        weather_used="",
    )


def _safe_parse_llm_json(text: str) -> dict | None:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.strip("`")
        if stripped.lower().startswith("json"):
            stripped = stripped[4:].strip()

    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(stripped[start : end + 1])
            except json.JSONDecodeError:
                return None
    return None


async def _llm_rank_outfit(
    location_text: str,
    temperature: int,
    condition: str,
    weather_tag: str,
    component_candidates: dict[str, list[dict]],
) -> tuple[WeatherRecommendationResponse | None, str]:
    api_key = settings.groq_api_key
    if not api_key:
        return None, "missing_api_key"

    client = Groq(api_key=api_key)
    models_to_try = [settings.groq_primary_model, settings.groq_fallback_model]

    compact_candidates: dict[str, list[dict]] = {}
    for component, items in component_candidates.items():
        compact_candidates[component] = [
            {
                "product_id": item.get("_id"),
                "name": item.get("name"),
                "category": item.get("category"),
                "style": item.get("style"),
                "material": item.get("material", []),
                "weather": item.get("weather"),
                "temperature_range": item.get("temperature_range"),
                "color": item.get("color"),
                "price": item.get("price"),
            }
            for item in items[:8]
        ]

    prompt = f"""
You are a fashion outfit recommendation engine.

Weather context:
- location: {location_text}
- condition: {condition}
- temperature_c: {temperature}
- normalized_weather_tag: {weather_tag}

Required outfit components (exactly 4): top, bottom, shoes, accessory.
Choose exactly one product_id for each component from the given candidates.

Return ONLY valid JSON in this exact shape:
{{
  "outfit": [
    {{"component":"top","product_id":"...","reason":"..."}},
    {{"component":"bottom","product_id":"...","reason":"..."}},
    {{"component":"shoes","product_id":"...","reason":"..."}},
    {{"component":"accessory","product_id":"...","reason":"..."}}
  ],
  "overall_explanation":"..."
}}

Candidates by component:
{json.dumps(compact_candidates, ensure_ascii=True)}
"""

    def _run_model_call(model_name: str):
        return client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )

    response = None
    used_model = ""
    last_error = ""
    for model_name in models_to_try:
        if not model_name:
            continue
        try:
            response = await asyncio.wait_for(asyncio.to_thread(_run_model_call, model_name), timeout=12)
            used_model = model_name
            break
        except Exception as exc:
            err_text = str(exc)
            last_error = f"groq_call_failed:{type(exc).__name__}:{err_text[:160]}"
            # Try fallback model on quota/rate/exhaustion issues.
            lowered = err_text.lower()
            if any(token in lowered for token in ["resource_exhausted", "quota", "rate limit", "429"]):
                continue
            return None, last_error

    if response is None:
        return None, last_error or "groq_call_failed:no_model_response"

    response_text = (
        response.choices[0].message.content
        if response.choices and response.choices[0].message
        else ""
    )

    parsed = _safe_parse_llm_json(response_text or "")
    if not parsed:
        return None, "invalid_json_from_groq"

    outfit_data = parsed.get("outfit")
    overall = parsed.get("overall_explanation", "")
    if not isinstance(outfit_data, list):
        return None, "missing_outfit_array"

    valid_component_ids = {
        component: {item.get("_id") for item in items}
        for component, items in component_candidates.items()
    }

    normalized_outfit: list[OutfitItem] = []
    for component in ["top", "bottom", "shoes", "accessory"]:
        match = next(
            (
                row
                for row in outfit_data
                if isinstance(row, dict)
                and str(row.get("component", "")).lower() == component
                and str(row.get("product_id", "")) in valid_component_ids.get(component, set())
            ),
            None,
        )
        if not match:
            return None, f"missing_component:{component}"

        selected_product = next(
            (
                item
                for item in component_candidates.get(component, [])
                if str(item.get("_id", "")) == str(match.get("product_id", ""))
            ),
            None,
        )
        if not selected_product:
            return None, f"invalid_product_id_for:{component}"

        normalized_outfit.append(
            OutfitItem(
                component=component,
                product_id=str(match.get("product_id")),
                reason=str(match.get("reason", "")).strip() or "Recommended for current weather.",
                product={
                    "_id": selected_product.get("_id", ""),
                    "name": selected_product.get("name", ""),
                    "image_url": selected_product.get("image_url", ""),
                    "price": selected_product.get("price", 0),
                    "category": selected_product.get("category", ""),
                    "section": selected_product.get("section", ""),
                    "color": selected_product.get("color", ""),
                },
            )
        )

    return WeatherRecommendationResponse(
        outfit=normalized_outfit,
        overall_explanation=str(overall).strip() or "Selected weather-appropriate outfit across required components.",
        source=used_model or settings.groq_primary_model,
        location_used=location_text,
        weather_used=f"{temperature}C {condition}",
        ai_status="used",
        ai_error="",
    ), ""


async def recommend_outfit(payload: WeatherRecommendationRequest) -> WeatherRecommendationResponse:
    profile = await get_profile(payload.user_id)
    location_text = (payload.location or profile.get("location") or "Unknown location").strip()

    weather_tag = _normalize_weather(payload.condition)
    component_candidates = await _fetch_candidates_by_component(payload.temperature, weather_tag)

    llm_result, llm_error = await _llm_rank_outfit(
        location_text=location_text,
        temperature=payload.temperature,
        condition=payload.condition,
        weather_tag=weather_tag,
        component_candidates=component_candidates,
    )

    if llm_result:
        return llm_result

    fallback = _deterministic_fallback(
        component_candidates=component_candidates,
        location_text=location_text,
        temperature=payload.temperature,
        condition=payload.condition,
    )
    fallback.location_used = location_text
    fallback.weather_used = f"{payload.temperature}C {payload.condition}"
    fallback.ai_status = "fallback"
    fallback.ai_error = llm_error
    return fallback

from pathlib import Path
from urllib.parse import quote

from bson.errors import InvalidId
from fastapi import HTTPException, status

from app.core.config import settings
from app.db.mongodb import get_database
from app.schemas.product_schema import ProductCreate
from app.utils.serializers import parse_object_id, serialize_mongo_document

SECTION_CYCLE = ["store", "quick-store", "weather-store", "wardrobe", "ai-style"]
SECTION_VALUES = set(SECTION_CYCLE)


def _project_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _detect_color(file_name: str) -> str:
    normalized = file_name.lower()
    color_map = {
        "black": "black",
        "blue": "blue",
        "white": "white",
        "grey": "grey",
        "gray": "grey",
        "red": "red",
        "silver": "silver",
        "navy": "navy",
        "lime": "lime",
        "org": "orange",
    }
    for key, color in color_map.items():
        if key in normalized:
            return color
    return "neutral"


def _infer_tags(file_name: str, section: str) -> dict:
    normalized = file_name.lower()

    if "jacket" in normalized:
        category = "jacket"
        season = ["winter", "fall"]
        weather = ["cold", "mild"]
        temp_range = [8, 20]
        material = ["denim", "cotton"]
        style = ["casual", "street"]
    elif "tshirt" in normalized:
        category = "tshirt"
        season = ["spring", "summer"]
        weather = ["warm", "mild"]
        temp_range = [20, 36]
        material = ["cotton"]
        style = ["casual"]
    elif "pants" in normalized:
        category = "pants"
        season = ["all-season"]
        weather = ["mild", "warm", "cold"]
        temp_range = [12, 30]
        material = ["cotton", "denim"]
        style = ["casual", "smart-casual"]
    elif "shoe" in normalized or "nike" in normalized:
        category = "shoes"
        season = ["all-season"]
        weather = ["mild", "warm"]
        temp_range = [16, 34]
        material = ["synthetic", "mesh"]
        style = ["street", "sporty"]
    elif "watch" in normalized:
        category = "watch"
        season = ["all-season"]
        weather = ["mild", "warm", "cold"]
        temp_range = [0, 45]
        material = ["metal", "leather"]
        style = ["minimal", "premium"]
    elif "hat" in normalized:
        category = "hat"
        season = ["summer", "spring"]
        weather = ["warm", "sunny"]
        temp_range = [22, 38]
        material = ["cotton", "polyester"]
        style = ["casual", "street"]
    else:
        category = "apparel"
        season = ["all-season"]
        weather = ["mild"]
        temp_range = [16, 30]
        material = ["cotton"]
        style = ["casual"]

    if section == "weather-store":
        weather = sorted(set(weather + ["rainy", "windy", "cold", "mild"]))
        temp_range = [6, 28]

    return {
        "category": category,
        "season": season,
        "weather": weather,
        "temperature_range": temp_range,
        "material": material,
        "style": style,
        "color": _detect_color(file_name),
        "temp_min": temp_range[0],
        "temp_max": temp_range[1],
    }


async def _ensure_product_indexes() -> None:
    database = get_database()
    await database.products.create_index("section")
    await database.products.create_index("category")
    await database.products.create_index("weather")
    await database.products.create_index("season")
    await database.products.create_index("style")
    await database.products.create_index("color")
    await database.products.create_index([("temp_min", 1), ("temp_max", 1)])


def _build_seed_products_from_local_images() -> list[dict]:
    images_dir = _project_root() / "frontend" / "public" / "images" / "products"
    if not images_dir.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Image folder not found at: {images_dir}",
        )

    image_files = sorted(
        [
            path
            for path in images_dir.iterdir()
            if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif"}
        ],
        key=lambda file_path: file_path.name.lower(),
    )

    if not image_files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid image files found in frontend/public/images/products",
        )

    seeded_products: list[dict] = []
    for index, image_path in enumerate(image_files):
        base_name = image_path.stem.replace("_", " ").strip()
        product_name = " ".join(word.capitalize() for word in base_name.split())
        section = SECTION_CYCLE[index % len(SECTION_CYCLE)]
        tags = _infer_tags(image_path.name, section)

        seeded_products.append(
            {
                "name": product_name,
                "description": f"{product_name} selected for the {section.replace('-', ' ')} collection.",
                "price": round(24.99 + (index * 7.35), 2),
                "image_url": f"{settings.backend_base_url}/media/products/{quote(image_path.name)}",
                "section": section,
                "stock": 8 + (index * 3),
                "rating": round(4.0 + ((index % 10) * 0.1), 1),
                **tags,
            }
        )

    return seeded_products


async def list_products(
    category: str | None = None,
    section: str | None = None,
    weather: str | None = None,
    season: str | None = None,
    style: str | None = None,
    color: str | None = None,
    temperature: int | None = None,
    limit: int = 200,
) -> list[dict]:
    database = get_database()
    await _ensure_product_indexes()

    query: dict = {}

    # Backward-compatible handling: existing frontend still uses category=weather-store.
    if section:
        query["section"] = section
    elif category:
        if category in SECTION_VALUES:
            query["section"] = category
        else:
            query["category"] = category

    if weather:
        query["weather"] = weather.lower()
    if season:
        query["season"] = season.lower()
    if style:
        query["style"] = style.lower()
    if color:
        query["color"] = color.lower()
    if temperature is not None:
        query["temp_min"] = {"$lte": temperature}
        query["temp_max"] = {"$gte": temperature}

    safe_limit = max(1, min(limit, 500))

    cursor = database.products.find(query).sort("_id", -1)
    products = await cursor.to_list(length=safe_limit)
    return [serialize_mongo_document(product) for product in products]


async def recommendation_candidates(
    temperature: int,
    weather: str | None = None,
    season: str | None = None,
    style: str | None = None,
    color: str | None = None,
    category: str | None = None,
    limit: int = 50,
) -> list[dict]:
    database = get_database()
    await _ensure_product_indexes()

    query: dict = {
        "temp_min": {"$lte": temperature},
        "temp_max": {"$gte": temperature},
    }

    if weather:
        query["weather"] = weather.lower()
    if season:
        query["season"] = season.lower()
    if style:
        query["style"] = style.lower()
    if color:
        query["color"] = color.lower()
    if category:
        query["category"] = category.lower()

    safe_limit = max(1, min(limit, 200))
    cursor = database.products.find(query).sort("rating", -1)
    products = await cursor.to_list(length=safe_limit)

    return [serialize_mongo_document(product) for product in products]


async def get_product_by_id(product_id: str) -> dict:
    database = get_database()

    try:
        object_id = parse_object_id(product_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid product id format",
        )

    product = await database.products.find_one({"_id": object_id})
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    return serialize_mongo_document(product)


async def create_product(payload: ProductCreate) -> dict:
    database = get_database()
    await _ensure_product_indexes()
    new_product = payload.model_dump()

    if len(new_product.get("temperature_range", [])) == 2:
        new_product["temp_min"] = int(new_product["temperature_range"][0])
        new_product["temp_max"] = int(new_product["temperature_range"][1])

    result = await database.products.insert_one(new_product)
    created_product = await database.products.find_one({"_id": result.inserted_id})

    if not created_product:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create product")

    return serialize_mongo_document(created_product)


async def seed_products() -> dict:
    database = get_database()
    await _ensure_product_indexes()
    products = _build_seed_products_from_local_images()

    await database.products.delete_many({})
    await database.products.insert_many(products)

    return {"message": "Products seeded from frontend/public/images/products", "count": len(products)}

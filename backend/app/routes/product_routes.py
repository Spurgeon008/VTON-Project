from fastapi import APIRouter, Query, status

from app.controllers.product_controller import (
    create_product,
    get_product_by_id,
    list_products,
    recommendation_candidates,
    seed_products,
)
from app.schemas.product_schema import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    RecommendationCandidatesResponse,
)

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ProductListResponse)
async def get_products(
    category: str | None = Query(default=None),
    section: str | None = Query(default=None),
    weather: str | None = Query(default=None),
    season: str | None = Query(default=None),
    style: str | None = Query(default=None),
    color: str | None = Query(default=None),
    temperature: int | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=500),
) -> ProductListResponse:
    products = await list_products(
        category=category,
        section=section,
        weather=weather,
        season=season,
        style=style,
        color=color,
        temperature=temperature,
        limit=limit,
    )
    return ProductListResponse(data=products)


@router.get("/recommendation-candidates", response_model=RecommendationCandidatesResponse)
async def get_recommendation_candidates(
    temperature: int = Query(...),
    weather: str | None = Query(default=None),
    season: str | None = Query(default=None),
    style: str | None = Query(default=None),
    color: str | None = Query(default=None),
    category: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
) -> RecommendationCandidatesResponse:
    products = await recommendation_candidates(
        temperature=temperature,
        weather=weather,
        season=season,
        style=style,
        color=color,
        category=category,
        limit=limit,
    )
    return RecommendationCandidatesResponse(data=products, count=len(products))


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str) -> ProductResponse:
    product = await get_product_by_id(product_id)
    return ProductResponse.model_validate(product)


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def post_product(payload: ProductCreate) -> ProductResponse:
    product = await create_product(payload)
    return ProductResponse.model_validate(product)


@router.post("/seed", status_code=status.HTTP_201_CREATED)
async def seed_catalog() -> dict:
    return await seed_products()

from pydantic import BaseModel, Field

from app.models.product_model import Product


class ProductCreate(Product):
    pass


class ProductResponse(Product):
    id: str = Field(alias="_id")


class ProductListResponse(BaseModel):
    data: list[ProductResponse]


class RecommendationCandidatesResponse(BaseModel):
    data: list[ProductResponse]
    count: int

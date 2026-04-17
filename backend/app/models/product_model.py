from typing import Literal

from pydantic import BaseModel, Field


class Product(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = Field(min_length=5, max_length=500)
    price: float = Field(gt=0)
    image_url: str = Field(default="")
    section: Literal["store", "quick-store", "weather-store", "wardrobe", "ai-style"] = "store"
    category: str = Field(default="topwear", min_length=2, max_length=64)
    season: list[str] = Field(default_factory=list)
    weather: list[str] = Field(default_factory=list)
    temperature_range: list[int] = Field(default_factory=lambda: [18, 28], min_length=2, max_length=2)
    material: list[str] = Field(default_factory=list)
    style: list[str] = Field(default_factory=list)
    color: str = Field(default="neutral", min_length=2, max_length=32)
    temp_min: int = Field(default=18)
    temp_max: int = Field(default=28)
    stock: int = Field(ge=0, default=0)
    rating: float = Field(ge=0, le=5, default=0)

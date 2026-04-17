from pydantic import BaseModel, Field


class WeatherRecommendationRequest(BaseModel):
    user_id: str = Field(default="default-user")
    temperature: int = Field(..., ge=-30, le=60)
    condition: str = Field(..., min_length=2, max_length=64)
    location: str | None = Field(default=None, max_length=180)


class OutfitItem(BaseModel):
    component: str
    product_id: str
    reason: str
    product: dict


class WeatherRecommendationResponse(BaseModel):
    outfit: list[OutfitItem]
    overall_explanation: str
    source: str
    location_used: str
    weather_used: str
    ai_status: str = "not_attempted"
    ai_error: str = ""

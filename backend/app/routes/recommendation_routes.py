from fastapi import APIRouter

from app.controllers.recommendation_controller import recommend_outfit
from app.schemas.recommendation_schema import WeatherRecommendationRequest, WeatherRecommendationResponse

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("/weather-outfit", response_model=WeatherRecommendationResponse)
async def weather_outfit(payload: WeatherRecommendationRequest) -> WeatherRecommendationResponse:
    return await recommend_outfit(payload)

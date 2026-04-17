from fastapi import APIRouter, Query, status

from app.controllers.profile_controller import get_profile, upsert_profile
from app.schemas.profile_schema import UserProfileApiResponse, UserProfileResponse, UserProfileUpsert

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=UserProfileApiResponse)
async def get_user_profile(user_id: str = Query(default="default-user")) -> UserProfileApiResponse:
    profile = await get_profile(user_id=user_id)
    return UserProfileApiResponse(data=UserProfileResponse.model_validate(profile))


@router.put("", response_model=UserProfileApiResponse, status_code=status.HTTP_200_OK)
async def put_user_profile(payload: UserProfileUpsert) -> UserProfileApiResponse:
    profile = await upsert_profile(payload)
    return UserProfileApiResponse(data=UserProfileResponse.model_validate(profile))

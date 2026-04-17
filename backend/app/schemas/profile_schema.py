from pydantic import BaseModel

from app.models.profile_model import UserProfile


class UserProfileUpsert(UserProfile):
    pass


class UserProfileResponse(UserProfile):
    pass


class UserProfileApiResponse(BaseModel):
    data: UserProfileResponse

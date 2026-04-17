from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    user_id: str = Field(default="default-user", min_length=1, max_length=120)
    name: str = Field(default="", max_length=120)
    gender: str = Field(default="", max_length=40)
    age: int | None = Field(default=None, ge=1, le=120)
    weight: float | None = Field(default=None, gt=0, le=500)
    location: str = Field(default="", max_length=180)
    head_shot: str = Field(default="")
    half_body_shot: str = Field(default="")
    full_body_shot: str = Field(default="")

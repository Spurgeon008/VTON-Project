from app.db.mongodb import get_database
from app.schemas.profile_schema import UserProfileUpsert


def _default_profile(user_id: str = "default-user") -> dict:
    return {
        "user_id": user_id,
        "name": "",
        "gender": "",
        "age": None,
        "weight": None,
        "location": "",
        "head_shot": "",
        "half_body_shot": "",
        "full_body_shot": "",
    }


async def get_profile(user_id: str = "default-user") -> dict:
    database = get_database()
    await database.user_profiles.create_index("user_id", unique=True)

    profile = await database.user_profiles.find_one({"user_id": user_id}, {"_id": 0})
    return profile if profile else _default_profile(user_id)


async def upsert_profile(payload: UserProfileUpsert) -> dict:
    database = get_database()
    await database.user_profiles.create_index("user_id", unique=True)

    profile_data = payload.model_dump()

    await database.user_profiles.update_one(
        {"user_id": profile_data["user_id"]},
        {"$set": profile_data},
        upsert=True,
    )

    return await get_profile(profile_data["user_id"])

from fastapi import APIRouter

from app.db.mongodb import get_database

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health_check() -> dict:
    database = get_database()
    await database.command("ping")
    return {"status": "ok", "database": "connected"}

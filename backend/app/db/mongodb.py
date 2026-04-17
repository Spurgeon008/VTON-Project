from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings


class MongoDatabase:
    client: AsyncIOMotorClient | None = None
    database: AsyncIOMotorDatabase | None = None


mongo_db = MongoDatabase()


async def connect_to_mongo() -> None:
    mongo_db.client = AsyncIOMotorClient(settings.mongo_uri)
    mongo_db.database = mongo_db.client[settings.mongo_db_name]


async def close_mongo_connection() -> None:
    if mongo_db.client is not None:
        mongo_db.client.close()
        mongo_db.client = None
        mongo_db.database = None


def get_database() -> AsyncIOMotorDatabase:
    if mongo_db.database is None:
        raise RuntimeError("Database connection has not been initialized")
    return mongo_db.database

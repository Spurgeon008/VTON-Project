from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.db.mongodb import close_mongo_connection, connect_to_mongo
from app.routes.health_routes import router as health_router
from app.routes.profile_routes import router as profile_router
from app.routes.product_routes import router as product_router
from app.routes.recommendation_routes import router as recommendation_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    await connect_to_mongo()
    yield
    await close_mongo_connection()


app = FastAPI(title="FashionAI API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(product_router, prefix="/api")
app.include_router(profile_router, prefix="/api")
app.include_router(recommendation_router, prefix="/api")

public_images_dir = Path(__file__).resolve().parents[2] / "frontend" / "public" / "images"
if public_images_dir.exists():
    app.mount("/media", StaticFiles(directory=public_images_dir), name="media")


@app.get("/")
async def root() -> dict:
    return {"message": "FashionAI FastAPI backend is running"}

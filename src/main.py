from fastapi import FastAPI

from src.config import get_settings
from src.routers.v1.health import router as health_router

settings = get_settings()

app = FastAPI(
    title=settings.service_name,
    version=settings.app_version,
)
app.include_router(health_router, prefix="/api/v1")

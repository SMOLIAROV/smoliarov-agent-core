from fastapi import APIRouter
from api.endpoints.health.router import router as health_router


router = APIRouter()


router.include_router(health_router, tags=["Health"])
from fastapi import APIRouter

from api.endpoints.v1.auth.router import router as auth_router
from api.endpoints.v1.chat.router import router as chat_router
from api.endpoints.v1.health.router import router as health_router

router = APIRouter()


router.include_router(health_router, tags=["Health"])
router.include_router(chat_router, tags=["Chat"])
router.include_router(auth_router, tags=["Auth"])

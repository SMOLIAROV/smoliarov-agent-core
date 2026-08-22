from fastapi import APIRouter
from api.endpoints.health.router import router as health_router
from api.endpoints.chat.router import router as chat_router

router = APIRouter()


router.include_router(health_router, tags=["Health"])
router.include_router(chat_router, tags=["Chat"])
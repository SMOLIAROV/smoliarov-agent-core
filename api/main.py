from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.core.config import settings
from api.core.responses.errors.handlers import register_exception_handlers
from api.endpoints.v1.router import router as api_router

app = FastAPI(
    title="SMOLIAROV AI Agent API",
    version="0.1.0",
    debug=settings.DEBUG,
    redirect_slashes=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.WIDGET_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(api_router, prefix="/v1")

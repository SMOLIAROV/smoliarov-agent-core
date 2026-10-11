import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.core.config import settings
from api.core.responses.errors.handlers import register_exception_handlers
from api.endpoints.v1.router import router as api_router
from api.openapi import install_auto_openapi

logging.basicConfig(level=logging.WARNING)
app = FastAPI(
    title="SMOLIAROV AI Agent API",
    description=(
        "API facade between the client and the AI agent runtime.\n\n"
        "Success: `{success: {code, data}}`. "
        "Error: `{error: {code, ...}}`."
    ),
    version="0.1.0",
    contact={
        "name": "Smoliarov Denis Nikolaevich",
        "url": "https://smoliarov.online",
        "email": "info@smoliarov.online",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
    openapi_tags=[
        {"name": "Health", "description": "Service availability check."},
        {"name": "Chat", "description": "Send messages and receive LLM responses."},
        {
            "name": "Auth",
            "description": "Authentication: anonymous and "
            "email with verification code.",
        },
    ],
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

install_auto_openapi(app)

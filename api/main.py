import os

from fastapi import FastAPI
from api.endpoints.v1.router import router as api_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="SMOLIAROV AI Agent API",
    version="0.1.0",
    debug=True,
    redirect_slashes=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("WIDGET_URL")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(api_router, prefix="/v1")
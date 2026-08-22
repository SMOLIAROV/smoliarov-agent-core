from fastapi import FastAPI
from api.endpoints.v1.router import router as api_router

app = FastAPI(
    title="SMOLIAROV AI Agent API",
    version="0.1.0",
    debug=True,
    redirect_slashes=False,
)

app.include_router(api_router, prefix="/v1")
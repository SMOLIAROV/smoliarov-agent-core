import os

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.core.exceptions import (
    DomainError,
    EmailAlreadyExistsError,
    InvalidVerificationCodeError,
    SessionExpiredError,
    SessionNotFoundError,
    SessionRevokedError,
)
from api.endpoints.v1.router import router as api_router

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


_ERROR_STATUS: dict[type[DomainError], int] = {
    EmailAlreadyExistsError: status.HTTP_409_CONFLICT,
    InvalidVerificationCodeError: status.HTTP_400_BAD_REQUEST,
    SessionNotFoundError: status.HTTP_401_UNAUTHORIZED,
    SessionRevokedError: status.HTTP_401_UNAUTHORIZED,
    SessionExpiredError: status.HTTP_401_UNAUTHORIZED,
}


@app.exception_handler(DomainError)
async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    code = _ERROR_STATUS.get(type(exc), status.HTTP_500_INTERNAL_SERVER_ERROR)
    return JSONResponse(status_code=code, content={"detail": str(exc)})
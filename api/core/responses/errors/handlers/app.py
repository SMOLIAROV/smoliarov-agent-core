from starlette.requests import Request
from starlette.responses import JSONResponse

from api.core.responses.errors.base import AppError


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code}},
    )

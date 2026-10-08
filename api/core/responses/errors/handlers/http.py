from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse

from api.core.responses.errors.constants.codes.http import HttpCode


async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": HttpCode.for_status(exc.status_code)}},
        headers=exc.headers,
    )

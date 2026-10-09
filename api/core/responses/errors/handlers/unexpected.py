import logging
from http import HTTPStatus

from starlette.requests import Request
from starlette.responses import JSONResponse

from api.core.responses.codes.errors import CommonErrorCodes

logger = logging.getLogger(__name__)


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception", extra={"path": request.url.path})
    return JSONResponse(
        status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
        content={"error": {"code": CommonErrorCodes.INTERNAL_ERROR}},
    )

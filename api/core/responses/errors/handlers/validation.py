from http import HTTPStatus

from fastapi.exceptions import RequestValidationError
from starlette.requests import Request
from starlette.responses import JSONResponse

from api.core.responses.codes.errors.common import CommonErrorCodes
from api.core.responses.codes.errors.validation import (
    PYDANTIC_TYPE_TO_CODE,
    ValidationErrorCodes,
)


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    issues = []
    for err in exc.errors():
        loc = err.get("loc", ())
        field_parts = loc[1:]
        if not field_parts:
            continue
        issues.append(
            {
                "field": ".".join(str(p) for p in field_parts),
                "code": PYDANTIC_TYPE_TO_CODE.get(
                    err.get("type", ""), ValidationErrorCodes.INVALID
                ),
            }
        )

    return JSONResponse(
        status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        content={
            "error": {"code": CommonErrorCodes.VALIDATION_ERROR, "issues": issues}
        },
    )

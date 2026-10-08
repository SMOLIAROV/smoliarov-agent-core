from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from api.core.responses.errors.base import AppError
from api.core.responses.errors.handlers.app import app_error_handler
from api.core.responses.errors.handlers.http import http_exception_handler
from api.core.responses.errors.handlers.unexpected import unhandled_exception_handler
from api.core.responses.errors.handlers.validation import validation_error_handler


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)

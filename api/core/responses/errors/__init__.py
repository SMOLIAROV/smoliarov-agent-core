from api.core.responses.errors.base import AppError, DomainError, InfrastructureError
from api.core.responses.errors.domain.auth import (
    EmailAlreadyExistsError,
    InvalidVerificationCodeError,
    SessionExpiredError,
    SessionNotFoundError,
    SessionRevokedError,
    VerificationCodeCooldownError,
)
from api.core.responses.errors.handlers import register_exception_handlers
from api.core.responses.errors.infrastructure.auth import VerificationCodeDeliveryError
from api.core.responses.errors.infrastructure.chat import ChatSaveFailedError
from api.core.responses.errors.infrastructure.common import InternalServerError
from api.core.responses.errors.infrastructure.llm import (
    LLMBadResponseError,
    LLMTimeoutError,
    LLMUnavailableError,
)

__all__ = [
    "AppError",
    "DomainError",
    "InfrastructureError",
    "EmailAlreadyExistsError",
    "InvalidVerificationCodeError",
    "SessionExpiredError",
    "SessionNotFoundError",
    "SessionRevokedError",
    "VerificationCodeCooldownError",
    "VerificationCodeDeliveryError",
    "ChatSaveFailedError",
    "InternalServerError",
    "LLMUnavailableError",
    "LLMTimeoutError",
    "LLMBadResponseError",
    "register_exception_handlers",
]

from api.core.errors.base import AppError, DomainError, InfrastructureError

# Domain errors
from api.core.errors.domain.auth import (
    EmailAlreadyExistsError,
    InvalidVerificationCodeError,
    SessionExpiredError,
    SessionNotFoundError,
    SessionRevokedError,
    VerificationCodeCooldownError,
)

# Infrastructure errors
from api.core.errors.infrastructure.auth import VerificationCodeDeliveryError
from api.core.errors.infrastructure.chat import ChatSaveFailedError
from api.core.errors.infrastructure.common import InternalServerError

__all__ = [
    # Base
    "AppError",
    "DomainError",
    "InfrastructureError",
    # Domain
    "EmailAlreadyExistsError",
    "InvalidVerificationCodeError",
    "SessionExpiredError",
    "SessionNotFoundError",
    "SessionRevokedError",
    "VerificationCodeCooldownError",
    # Infrastructure
    "VerificationCodeDeliveryError",
    "ChatSaveFailedError",
    "InternalServerError",
]

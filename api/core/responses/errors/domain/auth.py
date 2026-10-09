from http import HTTPStatus

from api.core.responses.codes.errors import AuthErrorCodes
from api.core.responses.errors.base import DomainError


class EmailAlreadyExistsError(DomainError):
    status_code = HTTPStatus.CONFLICT
    code = AuthErrorCodes.EMAIL_ALREADY_EXISTS


class InvalidVerificationCodeError(DomainError):
    status_code = HTTPStatus.BAD_REQUEST
    code = AuthErrorCodes.INVALID_VERIFICATION_CODE


class SessionNotFoundError(DomainError):
    status_code = HTTPStatus.UNAUTHORIZED
    code = AuthErrorCodes.SESSION_NOT_FOUND


class SessionRevokedError(DomainError):
    status_code = HTTPStatus.UNAUTHORIZED
    code = AuthErrorCodes.SESSION_REVOKED


class SessionExpiredError(DomainError):
    status_code = HTTPStatus.UNAUTHORIZED
    code = AuthErrorCodes.SESSION_EXPIRED


class VerificationCodeCooldownError(DomainError):
    status_code = HTTPStatus.TOO_MANY_REQUESTS
    code = AuthErrorCodes.VERIFICATION_CODE_COOLDOWN

from http import HTTPStatus

from api.core.responses.errors.base import DomainError
from api.core.responses.errors.constants.codes import AuthCode


class EmailAlreadyExistsError(DomainError):
    status_code = HTTPStatus.CONFLICT
    code = AuthCode.EMAIL_ALREADY_EXISTS


class InvalidVerificationCodeError(DomainError):
    status_code = HTTPStatus.BAD_REQUEST
    code = AuthCode.INVALID_VERIFICATION_CODE


class SessionNotFoundError(DomainError):
    status_code = HTTPStatus.UNAUTHORIZED
    code = AuthCode.SESSION_NOT_FOUND


class SessionRevokedError(DomainError):
    status_code = HTTPStatus.UNAUTHORIZED
    code = AuthCode.SESSION_REVOKED


class SessionExpiredError(DomainError):
    status_code = HTTPStatus.UNAUTHORIZED
    code = AuthCode.SESSION_EXPIRED


class VerificationCodeCooldownError(DomainError):
    status_code = HTTPStatus.TOO_MANY_REQUESTS
    code = AuthCode.VERIFICATION_CODE_COOLDOWN

from fastapi import status


class DomainError(Exception):
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    detail: str = "Internal server error"

    def __init__(self, detail: str | None = None) -> None:
        if detail is not None:
            self.detail = detail
        super().__init__(self.detail)

    def __str__(self) -> str:
        return self.detail


class InternalServerError(DomainError):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    detail = "Internal server error"


class EmailAlreadyExistsError(DomainError):
    status_code = status.HTTP_409_CONFLICT
    detail = "User already exists"


class InvalidVerificationCodeError(DomainError):
    status_code = status.HTTP_400_BAD_REQUEST
    detail = "Invalid verification code"


class SessionNotFoundError(DomainError):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Session not found"


class SessionRevokedError(DomainError):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Session revoked"


class SessionExpiredError(DomainError):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Session expired"


class VerificationCodeCooldownError(DomainError):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    detail = "Please wait before requesting another code"


class VerificationCodeDeliveryError(DomainError):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    detail = "Failed to deliver verification code"

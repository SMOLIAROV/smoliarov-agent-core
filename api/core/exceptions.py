from typing import Optional


class DomainError(Exception):
    default_message = "Error"

    def __init__(self, message: Optional[str] = None) -> None:
        super().__init__(message or self.default_message)

class EmailAlreadyExistsError(DomainError):
    default_message = "User already exists"

class InvalidVerificationCodeError(DomainError):
    default_message = "Invalid verification code"

class SessionNotFoundError(DomainError):
    default_message = "Could not validate credentials"

class SessionRevokedError(DomainError):
    default_message = "Session revoked"

class SessionExpiredError(DomainError):
    default_message = "Session expired"
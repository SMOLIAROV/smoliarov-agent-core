import re
from typing import Annotated, Literal

from email_validator import EmailNotValidError, validate_email
from pydantic import AfterValidator, BaseModel, field_validator


def normalize_email(value: str) -> str:
    try:
        return validate_email(value, check_deliverability=False).normalized
    except EmailNotValidError as e:
        raise ValueError(str(e)) from e


EmailAddress = Annotated[str, AfterValidator(normalize_email)]


class AuthIn(BaseModel):
    email: EmailAddress | None = None


class VerificationIn(BaseModel):
    email: EmailAddress
    code: str

    @field_validator("code")
    @classmethod
    def check_code(cls, value: str) -> str:
        if not re.fullmatch(r"\d{6}", value):
            raise ValueError("code must be 6 digits")
        return value


class ResendVerificationCodeIn(BaseModel):
    email: EmailAddress


class AuthOut(BaseModel):
    session_token: str


class AuthStatusOut(BaseModel):
    status: Literal["success", "error"]


class SessionValidationOut(BaseModel):
    valid: bool

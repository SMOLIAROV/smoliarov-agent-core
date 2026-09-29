import re
from typing import Literal, Optional

from email_validator import EmailNotValidError, validate_email
from pydantic import BaseModel, field_validator

# ─── input ───

class AuthIn(BaseModel):
    email: Optional[str] = None

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str | None) -> str | None:
        if v is None:
            return None
        try:
            return validate_email(v, check_deliverability=False).normalized
        except EmailNotValidError as e:
            raise ValueError(str(e)) from e

class VerificationIn(BaseModel):
    email: str
    code: str

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        try:
            return validate_email(v, check_deliverability=False).normalized
        except EmailNotValidError as e:
            raise ValueError(str(e)) from e

    @field_validator("code")
    @classmethod
    def check_code(cls, v: str) -> str:
        if not re.fullmatch(r"\d{6}", v):
            raise ValueError("code must be 6 digits")
        return v

# ─── output ───

class AuthOut(BaseModel):
    session_token: str

class AuthStatusOut(BaseModel):
    status: Literal["success", "error"]

class SessionValidationOut(BaseModel):
    valid: bool
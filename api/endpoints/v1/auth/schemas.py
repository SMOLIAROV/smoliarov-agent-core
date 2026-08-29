from typing import Optional

from pydantic import BaseModel, EmailStr


class AuthIn(BaseModel):
    email: Optional[EmailStr]

class AuthOut(BaseModel):
    session_token: str

class AuthVerificationOut(BaseModel):
    status: str
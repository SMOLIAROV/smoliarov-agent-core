from typing import Optional

from fastapi import Request
from pydantic import EmailStr
from sqlalchemy.orm import Session

from api.endpoints.v1.auth.repositories import AuthRepository
from api.endpoints.v1.auth.schemas import AuthOut, AuthVerificationOut

from api.db.models.user import User


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AuthRepository(db)

    def authenticate(self, request: Request, email: Optional[EmailStr] = None) -> AuthOut | AuthVerificationOut:
        if email is None:
            return self.authenticate_anonymous(request)

        return self.request_email_verification(email)

    def authenticate_anonymous(self, request: Request) -> AuthOut:
        user: User = self.repo.create_user()
        token = self.repo.create_session(request, user)

        self.db.commit()

        return AuthOut(
            session_token=token,
        )

    def request_email_verification(self, _email: EmailStr) -> AuthVerificationOut:
        return AuthVerificationOut(
            status="Success"
        )
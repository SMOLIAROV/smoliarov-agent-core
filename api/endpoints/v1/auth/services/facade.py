from fastapi import Request
from sqlalchemy.orm import Session as DBSession

from api.endpoints.v1.auth.repositories.AuthCreateRepository import AuthCreateRepository
from api.endpoints.v1.auth.repositories.AuthGetRepository import AuthGetRepository
from api.endpoints.v1.auth.repositories.AuthUpdateRepository import AuthUpdateRepository
from api.endpoints.v1.auth.schemas import AuthOut
from api.endpoints.v1.auth.services.anonymous import AnonymousAuthService
from api.endpoints.v1.auth.services.email import EmailAuthService


class AuthService:
    def __init__(self, db: DBSession):
        repo_create = AuthCreateRepository(db)
        repo_get = AuthGetRepository(db)
        repo_update = AuthUpdateRepository(db)

        self.db = db
        self.anonymous = AnonymousAuthService(repo_create)
        self.email = EmailAuthService(repo_create, repo_get, repo_update)

    def authenticate_anonymous(self, request: Request) -> AuthOut:
        return self.anonymous.authenticate(request)

    def authenticate_with_email(self, email: str) -> None:
        self.email.request_code(email)

    def verification_email(
        self,
        request: Request,
        email: str,
        user_code: str,
    ) -> AuthOut:
        return self.email.verify_code(
            request=request,
            email=email,
            user_code=user_code,
        )

    def resend_verification_code(self, email: str) -> None:
        self.email.request_code(email)

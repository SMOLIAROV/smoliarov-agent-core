from fastapi import Request
from sqlalchemy.orm import Session as DBSession

from api.endpoints.v1.auth.repositories.AuthCreateRepository import AuthCreateRepository
from api.endpoints.v1.auth.repositories.AuthGetRepository import AuthGetRepository
from api.endpoints.v1.auth.schemas import AuthOut, AuthStatusOut
from api.endpoints.v1.auth.services.anonymous import AnonymousAuthService
from api.endpoints.v1.auth.services.email import EmailAuthService


class AuthService:
    def __init__(self, db: DBSession):
        repo_create = AuthCreateRepository(db)
        repo_get = AuthGetRepository(db)

        self.db = db
        self.anonymous = AnonymousAuthService(repo_create)
        self.email = EmailAuthService(repo_create, repo_get)

    def authenticate_anonymous(self, request: Request) -> AuthOut:
        result: AuthOut = self.anonymous.authenticate(request)
        self.db.commit()
        return result

    def authenticate_with_email(self, email: str) -> AuthStatusOut:
        result: AuthStatusOut = self.email.request_code(email)
        self.db.commit()
        return result

    def verification_email(
        self, request: Request, email: str, user_code: str,
    ) -> AuthOut:
        result: AuthOut = self.email.verify_code(
            request=request,
            email=email,
            user_code=user_code
        )
        self.db.commit()
        return result
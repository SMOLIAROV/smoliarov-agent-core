from fastapi import Request

from api.endpoints.v1.auth.repositories.AuthCreateRepository import AuthCreateRepository
from api.endpoints.v1.auth.schemas import AuthOut


class AnonymousAuthService:
    def __init__(self, repo_create: AuthCreateRepository):
        self.repo_create = repo_create

    def authenticate(self, request: Request) -> AuthOut:
        user = self.repo_create.create_user()
        token = self.repo_create.create_session(request, user)
        return AuthOut(session_token=token)

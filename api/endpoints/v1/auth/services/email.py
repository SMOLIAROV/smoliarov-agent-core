from datetime import datetime, timezone
from typing import Optional

from fastapi import Request

from api.core.exceptions import EmailAlreadyExistsError, InvalidVerificationCodeError
from api.db.models import VerificationCode
from api.endpoints.v1.auth.repositories.AuthCreateRepository import AuthCreateRepository
from api.endpoints.v1.auth.repositories.AuthGetRepository import AuthGetRepository
from api.endpoints.v1.auth.schemas import AuthOut, AuthStatusOut


class EmailAuthService:
    def __init__(
        self,
        repo_create: AuthCreateRepository,
        repo_get: AuthGetRepository,
    ):
        self.repo_create = repo_create
        self.repo_get = repo_get

    def request_code(self, email: str) -> AuthStatusOut:
        plain_code: str = self.repo_create.create_verification_code(email)

        # TODO: send email with plain_code
        print(plain_code)

        return AuthStatusOut(status="success")

    def verify_code(self, request: Request, email: str, user_code: str) -> AuthOut:
        record: Optional[VerificationCode] = self.repo_get.get_valid_code(email)

        if not record or not record.verif_code(user_code):
            raise InvalidVerificationCodeError()

        record.used_at = datetime.now(timezone.utc)

        user = self.repo_get.get_user_by_email(email)
        if user is None:
            try:
                user = self.repo_create.create_user(email)
            except EmailAlreadyExistsError:
                user = self.repo_get.get_user_by_email(email)

                if user is None:
                    raise RuntimeError("User disappeared after race recovery")

        token: str = self.repo_create.create_session(request, user)

        return AuthOut(session_token=token)
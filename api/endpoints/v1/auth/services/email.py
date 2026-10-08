from datetime import datetime, timezone
from typing import Optional

from fastapi import Request

from api.core.config import settings
from api.core.responses.errors import (
    EmailAlreadyExistsError,
    InvalidVerificationCodeError,
    VerificationCodeCooldownError,
    VerificationCodeDeliveryError,
)
from api.db.models import VerificationCode
from api.endpoints.v1.auth.repositories.AuthCreateRepository import AuthCreateRepository
from api.endpoints.v1.auth.repositories.AuthGetRepository import AuthGetRepository
from api.endpoints.v1.auth.repositories.AuthUpdateRepository import AuthUpdateRepository
from api.endpoints.v1.auth.schemas import AuthOut, AuthStatusOut


class EmailAuthService:
    def __init__(
        self,
        repo_create: AuthCreateRepository,
        repo_get: AuthGetRepository,
        repo_update: AuthUpdateRepository,
    ):
        self.repo_create = repo_create
        self.repo_get = repo_get
        self.repo_update = repo_update

    def _send_verification_code(self, email: str) -> None:
        plain_code: str = self.repo_create.create_verification_code(email)

        # TODO: send email with plain_code
        print(plain_code)

    def request_code(self, email: str) -> AuthStatusOut:
        self.repo_update.lock_verification_codes(email)

        active_code: Optional[VerificationCode] = self.repo_get.get_valid_code(email)

        if active_code:
            if (
                datetime.now(timezone.utc) - active_code.created_at
                < settings.VERIFICATION_CODE_INTERVAL
            ):
                raise VerificationCodeCooldownError()

            try:
                self.repo_update.revoke_verification_code(active_code)
                self._send_verification_code(email)
            except Exception as e:
                raise VerificationCodeDeliveryError() from e

        elif active_code is None:
            try:
                self._send_verification_code(email)
            except Exception as e:
                raise VerificationCodeDeliveryError() from e

        return AuthStatusOut(status="success")

    def verify_code(self, request: Request, email: str, user_code: str) -> AuthOut:
        self.repo_update.lock_verification_codes(email)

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
                    raise VerificationCodeCooldownError()

        token: str = self.repo_create.create_session(request, user)

        return AuthOut(session_token=token)

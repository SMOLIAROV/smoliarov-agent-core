import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Request
from psycopg.errors import UniqueViolation
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as DBSession

from api.core.config import settings
from api.core.exceptions import EmailAlreadyExistsError
from api.core.security.token import create_token
from api.db.models import Session, VerificationCode
from api.db.models.user import User


class AuthCreateRepository:
    def __init__(self, db: DBSession):
        self.db = db

    def create_user(self, email: Optional[str] = None) -> User:
        user = User(email=email if email else None)
        self.db.add(user)

        try:
            self.db.flush()
        except IntegrityError as e:
            self.db.rollback()

            if isinstance(e.orig, UniqueViolation):
                raise EmailAlreadyExistsError() from e
            raise
        return user

    def create_session(self, request: Request, user: User) -> str:
        token, token_hash = create_token()

        session = Session(
            user=user,
            token_hash=token_hash,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent", ""),
            expires_at=(
                datetime.now(timezone.utc)
                + timedelta(days=settings.AUTH.TOKEN_TTL_DAYS)
            ),
        )

        self.db.add(session)
        self.db.flush()
        return token

    def create_verification_code(self, email: str) -> str:
        plain_code = f"{secrets.randbelow(1_000_000):06d}"

        record = VerificationCode(
            email=email,
            code_hash=VerificationCode.hash_code(plain_code)
        )
        self.db.add(record)
        self.db.flush()
        return plain_code
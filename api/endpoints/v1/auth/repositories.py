import datetime
from typing import Optional

from fastapi import Request
from sqlalchemy.orm import Session as DBSession

from api.core.config import settings
from api.core.security.token import create_token
from api.db.models import Session
from api.db.models.user import User


class AuthRepository:
    def __init__(self, db: DBSession):
        self.db = db

    def create_user(self, email: Optional[str] = None) -> User:
        user = User(email=email)
        self.db.add(user)

        return user

    def create_session(self, request: Request, user: User) -> str:
        token, token_hash = create_token()

        session = Session(
            user=user,
            token_hash=token_hash,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent", ""),
            expires_at=(
                datetime.datetime.now(datetime.UTC)
                + datetime.timedelta(days=settings.AUTH.TOKEN_TTL_DAYS)
            ),
        )

        self.db.add(session)

        return token
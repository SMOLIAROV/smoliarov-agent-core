from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session as DBSession

from api.db.models import User, VerificationCode


class AuthGetRepository:
    def __init__(self, db: DBSession):
        self.db = db

    def get_user_by_email(self, email: str) -> Optional[User]:
        return (
            self.db.query(User)
            .filter(User.email == email)
            .first()
        )

    def get_valid_code(self, email: str) -> Optional[VerificationCode]:
        now = datetime.now(timezone.utc)
        return (
            self.db.query(VerificationCode)
            .filter(
                VerificationCode.email == email,
                VerificationCode.used_at.is_(None),
                VerificationCode.revoked_at.is_(None),
                VerificationCode.expires_at > now,
            )
            .order_by(VerificationCode.created_at.desc())
            .first()
        )
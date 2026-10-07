from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.orm import Session as DBSession

from api.db.models import VerificationCode


class AuthUpdateRepository:
    def __init__(self, db: DBSession):
        self.db = db

    def lock_verification_codes(self, email: str) -> None:
        self.db.execute(
            text("SELECT pg_advisory_xact_lock(hashtextextended(:email, 0))"),
            {"email": email},
        )

    def revoke_verification_code(self, code: VerificationCode) -> None:
        code.revoked_at = datetime.now(timezone.utc)
        self.db.add(code)
        self.db.flush()

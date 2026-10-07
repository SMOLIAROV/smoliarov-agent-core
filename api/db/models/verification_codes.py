import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from sqlalchemy import UUID, CheckConstraint, DateTime, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column
from uuid6 import uuid7

from api.core.config import settings
from api.db.base import Base

CODE_TTL: timedelta = settings.CODE_TTL


def default_expires_at() -> datetime:
    return datetime.now(timezone.utc) + CODE_TTL


class VerificationCode(Base):
    __tablename__ = "verification_codes"

    __table_args__ = (
        CheckConstraint(
            "code_hash ~ '^\\$2[aby]\\$[0-9]{2}\\$[./A-Za-z0-9]{53}$'",
            name="ck_verification_codes_bcrypt_format",
        ),
        Index("ix_verification_email_created", "email", "created_at"),
        Index("ix_verification_codes_expires_at", "expires_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    code_hash: Mapped[str] = mapped_column(String(60), nullable=False)
    used_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=default_expires_at
    )
    revoked_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    @staticmethod
    def hash_code(plain: str) -> str:
        return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()

    def verif_code(self, plain: str) -> bool:
        return bcrypt.checkpw(plain.encode(), self.code_hash.encode())

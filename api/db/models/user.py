import uuid
from datetime import datetime

from uuid6 import uuid7
from sqlalchemy import UUID, String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from api.db.models import Session


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid7
    )
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    sessions: Mapped[list["Session"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
from datetime import UTC, datetime
from typing import Optional

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session as DBSession

from api.core.responses.errors import (
    SessionExpiredError,
    SessionNotFoundError,
    SessionRevokedError,
)
from api.core.security.token import hash_token
from api.db.base import get_db
from api.db.models.session import Session


def get_current_session(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        HTTPBearer(auto_error=False)
    ),
    db: DBSession = Depends(get_db),
) -> Session:
    if credentials is None:
        raise SessionNotFoundError()

    token = credentials.credentials
    token_hash = hash_token(token)

    record: Optional[Session] = (
        db.query(Session).filter(Session.token_hash == token_hash).first()
    )

    if record is None:
        raise SessionNotFoundError()

    if record.revoked_at is not None:
        raise SessionRevokedError()

    if record.expires_at <= datetime.now(UTC):
        raise SessionExpiredError()

    return record

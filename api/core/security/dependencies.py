from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session as DBSession

from api.core.security.token import hash_token
from api.db.models.session import Session

from api.db.base import get_db

from typing import Optional


def get_current_session(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: DBSession = Depends(get_db)
) -> Session:
    token = credentials.credentials
    token_hash = hash_token(token)

    session: Optional[Session] = (
        db.query(Session)
        .filter(Session.token_hash == token_hash)
        .first()
    )

    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )

    if session.revoked_at is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session revoked",
        )

    from datetime import datetime, UTC

    if session.expires_at <= datetime.now(UTC):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired",
        )

    return session
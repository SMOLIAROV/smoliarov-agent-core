from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from api.core.security.dependencies import get_current_session
from api.db.base import get_db
from api.endpoints.v1.auth.schemas import AuthOut, AuthIn, AuthVerificationOut
from api.endpoints.v1.auth.services import AuthService


router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


@router.post("")
def authenticate(
    request: Request,
    data: AuthIn,
    db: Session = Depends(get_db),
) -> AuthOut | AuthVerificationOut:
    return AuthService(db).authenticate(request, data.email)


@router.post("/validate")
def validate_session(
    _session: Session = Depends(get_current_session),
):
    return {
        "valid": True,
    }
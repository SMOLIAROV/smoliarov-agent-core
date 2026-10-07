from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session as DBSession

from api.core.security.dependencies import get_current_session
from api.db.base import get_db
from api.db.models.session import Session
from api.endpoints.v1.auth.schemas import (
    AuthIn,
    AuthOut,
    AuthStatusOut,
    ResendVerificationCodeIn,
    SessionValidationOut,
    VerificationIn,
)
from api.endpoints.v1.auth.services.facade import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("", response_model=AuthOut | AuthStatusOut)
def authenticate(
    request: Request,
    data: AuthIn,
    db: DBSession = Depends(get_db),
) -> AuthOut | AuthStatusOut:
    if data.email is not None:
        return AuthService(db).authenticate_with_email(email=data.email)
    return AuthService(db).authenticate_anonymous(request=request)


@router.post("/verif", response_model=AuthOut)
def verification(
    request: Request,
    data: VerificationIn,
    db: DBSession = Depends(get_db),
) -> AuthOut:
    return AuthService(db).verification_email(
        request=request,
        email=data.email,
        user_code=data.code,
    )


@router.post("/resend", response_model=AuthStatusOut)
def resend_verification_code(
    data: ResendVerificationCodeIn,
    db: DBSession = Depends(get_db),
) -> AuthStatusOut:
    return AuthService(db).resend_verification_code(email=data.email)


@router.post("/validate", response_model=SessionValidationOut)
def validate_session(
    _session: Session = Depends(get_current_session),
) -> SessionValidationOut:
    return SessionValidationOut(valid=True)

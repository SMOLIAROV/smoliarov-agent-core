from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session as DBSession

from api.core.responses.success.auth import (
    SuccessLogin,
    SuccessResendVerificationCode,
    SuccessSessionValid,
    SuccessVerificationCodeSent,
)
from api.core.security.dependencies import get_current_session
from api.db.base import get_db
from api.db.models.session import Session
from api.endpoints.v1.auth.schemas import (
    AuthIn,
    AuthOut,
    ResendVerificationCodeIn,
    VerificationIn,
)
from api.endpoints.v1.auth.services.facade import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("", response_model=SuccessVerificationCodeSent | SuccessLogin)
def authenticate(
    request: Request,
    data: AuthIn,
    db: DBSession = Depends(get_db),
) -> SuccessVerificationCodeSent | SuccessLogin:

    if data.email is not None:
        AuthService(db).authenticate_with_email(email=data.email)
        return SuccessVerificationCodeSent()

    result: AuthOut = AuthService(db).authenticate_anonymous(request=request)
    return SuccessLogin(session_token=result.session_token)


@router.post("/verif", response_model=SuccessLogin)
def verification(
    request: Request,
    data: VerificationIn,
    db: DBSession = Depends(get_db),
) -> SuccessLogin:
    result: AuthOut = AuthService(db).verification_email(
        request=request,
        email=data.email,
        user_code=data.code,
    )
    return SuccessLogin(session_token=result.session_token)


@router.post("/resend", response_model=SuccessResendVerificationCode)
def resend_verification_code(
    data: ResendVerificationCodeIn,
    db: DBSession = Depends(get_db),
) -> SuccessResendVerificationCode:
    AuthService(db).resend_verification_code(email=data.email)
    return SuccessResendVerificationCode()


@router.post("/validate", response_model=SuccessSessionValid)
def validate_session(
    _session: Session = Depends(get_current_session),
) -> SuccessSessionValid:
    return SuccessSessionValid()

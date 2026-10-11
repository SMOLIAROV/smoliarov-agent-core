from http import HTTPStatus

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session as DBSession
from starlette.responses import Response

from api.core.responses.errors import (
    InvalidVerificationCodeError,
    SessionExpiredError,
    SessionNotFoundError,
    SessionRevokedError,
    VerificationCodeCooldownError,
    VerificationCodeDeliveryError,
)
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
from api.openapi import documented_errors

router = APIRouter(prefix="/auth")


@router.post(
    "",
    response_model=SuccessLogin | SuccessVerificationCodeSent,
    summary="Start authentication",
    description=(
        "Creates an anonymous session (200), or creates an email verification "
        "code (201). Code delivery currently prints the code in the API process "
        "rather than sending an email."
    ),
    responses={
        HTTPStatus.CREATED: {
            "model": SuccessVerificationCodeSent,
            "description": "Success code sent",
        },
        **documented_errors(
            VerificationCodeCooldownError,
            VerificationCodeDeliveryError,
        ),
    },
)
def authenticate(
    request: Request,
    response: Response,
    data: AuthIn,
    db: DBSession = Depends(get_db),
) -> SuccessLogin | SuccessVerificationCodeSent:
    if data.email is not None:
        AuthService(db).authenticate_with_email(email=data.email)
        response.status_code = HTTPStatus.CREATED
        return SuccessVerificationCodeSent()

    result: AuthOut = AuthService(db).authenticate_anonymous(request=request)
    return SuccessLogin(session_token=result.session_token)


@router.post(
    "/verif",
    response_model=SuccessLogin,
    summary="Verify email code",
    description=(
        "Requires an active, unexpired verification code. Marks the code as used "
        "and creates a session for the verified email."
    ),
    responses=documented_errors(
        InvalidVerificationCodeError,
        VerificationCodeCooldownError,
    ),
)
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


@router.post(
    "/resend",
    response_model=SuccessResendVerificationCode,
    status_code=HTTPStatus.CREATED,
    responses=documented_errors(
        VerificationCodeCooldownError,
        VerificationCodeDeliveryError,
    ),
)
def resend_verification_code(
    data: ResendVerificationCodeIn,
    db: DBSession = Depends(get_db),
) -> SuccessResendVerificationCode:
    AuthService(db).resend_verification_code(email=data.email)
    return SuccessResendVerificationCode()


@router.post(
    "/validate",
    response_model=SuccessSessionValid,
    summary="Validate a session",
    responses=documented_errors(
        SessionRevokedError,
        SessionExpiredError,
        SessionNotFoundError,
    ),
)
def validate_session(
    _session: Session = Depends(get_current_session),
) -> SuccessSessionValid:
    return SuccessSessionValid()

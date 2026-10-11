from http import HTTPStatus
from typing import ClassVar

from api.core.responses.codes.success.auth import AuthSuccessCodes
from api.core.responses.success.base import SuccessResponse


class SuccessLogin(SuccessResponse):
    code: ClassVar[str] = AuthSuccessCodes.LOGIN
    session_token: str


class SuccessVerificationCodeSent(SuccessResponse):
    status_code: ClassVar[int] = HTTPStatus.CREATED
    code: ClassVar[str] = AuthSuccessCodes.VERIFICATION_CODE_SENT


class SuccessResendVerificationCode(SuccessVerificationCodeSent):
    status_code: ClassVar[int] = HTTPStatus.CREATED
    code: ClassVar[str] = AuthSuccessCodes.VERIFICATION_CODE_RESENT


class SuccessSessionValid(SuccessResponse):
    code: ClassVar[str] = AuthSuccessCodes.SESSION_VALID

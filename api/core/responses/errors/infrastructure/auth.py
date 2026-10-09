from http import HTTPStatus

from api.core.responses.codes.errors import AuthErrorCodes
from api.core.responses.errors.base import InfrastructureError


class VerificationCodeDeliveryError(InfrastructureError):
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR
    code = AuthErrorCodes.VERIFICATION_CODE_DELIVERY_FAILED

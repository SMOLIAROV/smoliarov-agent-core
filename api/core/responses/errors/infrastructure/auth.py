from http import HTTPStatus

from api.core.responses.errors.base import InfrastructureError
from api.core.responses.errors.constants.codes import AuthCode


class VerificationCodeDeliveryError(InfrastructureError):
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR
    code = AuthCode.VERIFICATION_CODE_DELIVERY_FAILED

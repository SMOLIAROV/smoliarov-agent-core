from api.core.responses.codes.errors import CommonErrorCodes
from api.core.responses.errors.base import InfrastructureError


class InternalServerError(InfrastructureError):
    code = CommonErrorCodes.INTERNAL_ERROR

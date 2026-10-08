from api.core.responses.errors.base import InfrastructureError
from api.core.responses.errors.constants.codes import CommonCode


class InternalServerError(InfrastructureError):
    code = CommonCode.INTERNAL_ERROR

from api.core.errors.base import InfrastructureError
from api.core.errors.constants.codes import CommonCode


class InternalServerError(InfrastructureError):
    code = CommonCode.INTERNAL_ERROR

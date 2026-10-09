from typing import ClassVar

from api.core.responses.codes.success.health import HealthSuccessCodes
from api.core.responses.success.base import SuccessResponse


class HealthOk(SuccessResponse):
    code: ClassVar[str] = HealthSuccessCodes.OK

from typing import ClassVar

from api.core.responses.codes.success import ChatSuccessCodes
from api.core.responses.success.base import SuccessResponse


class SuccessResponseSent(SuccessResponse):
    code: ClassVar[str] = ChatSuccessCodes.RESPONSE_SENT
    message: str

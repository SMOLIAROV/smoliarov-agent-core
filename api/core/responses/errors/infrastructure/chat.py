from http import HTTPStatus

from api.core.responses.codes.errors import ChatErrorCodes
from api.core.responses.errors.base import InfrastructureError


class ChatSaveFailedError(InfrastructureError):
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR
    code = ChatErrorCodes.SAVE_FAILED

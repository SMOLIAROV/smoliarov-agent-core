from http import HTTPStatus

from api.core.responses.errors.base import InfrastructureError
from api.core.responses.errors.constants.codes import ChatCode


class ChatSaveFailedError(InfrastructureError):
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR
    code = ChatCode.SAVE_FAILED

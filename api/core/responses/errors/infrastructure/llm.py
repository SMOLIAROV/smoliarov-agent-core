from http import HTTPStatus

from api.core.responses.errors import InfrastructureError
from api.core.responses.errors.constants.codes.llm import LLMCode


class LLMUnavailableError(InfrastructureError):
    status_code = HTTPStatus.SERVICE_UNAVAILABLE
    code = LLMCode.UNAVAILABLE


class LLMTimeoutError(InfrastructureError):
    status_code = HTTPStatus.GATEWAY_TIMEOUT
    code = LLMCode.TIMEOUT


class LLMBadResponseError(InfrastructureError):
    status_code = HTTPStatus.BAD_REQUEST
    code = LLMCode.BAD_RESPONSE

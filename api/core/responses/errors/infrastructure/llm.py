from http import HTTPStatus

from api.core.responses.codes.errors.llm import LLMErrorCodes
from api.core.responses.errors import InfrastructureError


class LLMUnavailableError(InfrastructureError):
    status_code = HTTPStatus.SERVICE_UNAVAILABLE
    code = LLMErrorCodes.UNAVAILABLE


class LLMTimeoutError(InfrastructureError):
    status_code = HTTPStatus.GATEWAY_TIMEOUT
    code = LLMErrorCodes.TIMEOUT


class LLMBadResponseError(InfrastructureError):
    status_code = HTTPStatus.BAD_REQUEST
    code = LLMErrorCodes.BAD_RESPONSE

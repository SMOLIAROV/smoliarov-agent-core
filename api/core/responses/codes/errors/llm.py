from api.core.responses.codes.errors import BaseCode


class LLMErrorCodes(BaseCode, prefix="LLM"):
    UNAVAILABLE = "UNAVAILABLE"
    TIMEOUT = "TIMEOUT"
    BAD_RESPONSE = "BAD_RESPONSE"

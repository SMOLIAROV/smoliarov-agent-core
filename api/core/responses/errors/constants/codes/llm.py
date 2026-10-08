from api.core.responses.errors.constants.codes import BaseCode


class LLMCode(BaseCode, prefix="LLM."):
    UNAVAILABLE = "UNAVAILABLE"
    TIMEOUT = "TIMEOUT"
    BAD_RESPONSE = "BAD_RESPONSE"

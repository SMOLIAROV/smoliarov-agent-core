from api.core.responses.codes.base import BaseCode


class ChatSuccessCodes(BaseCode, prefix="CHAT"):
    RESPONSE_SENT = "RESPONSE_SENT"

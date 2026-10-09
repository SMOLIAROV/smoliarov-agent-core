from api.core.responses.codes.base import BaseCode


class ChatErrorCodes(BaseCode, prefix="CHAT"):
    SAVE_FAILED = "SAVE_FAILED"

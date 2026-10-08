from api.core.responses.errors.constants.codes.base import BaseCode


class ChatCode(BaseCode, prefix="CHAT."):
    SAVE_FAILED = "SAVE_FAILED"

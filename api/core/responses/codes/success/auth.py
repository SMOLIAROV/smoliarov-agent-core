from api.core.responses.codes.base import BaseCode


class AuthSuccessCodes(BaseCode, prefix="AUTH"):
    LOGIN = "LOGIN"
    VERIFICATION_CODE_SENT = "VERIFICATION_CODE_SENT"
    VERIFICATION_CODE_RESENT = "VERIFICATION_CODE_RESENT"
    SESSION_VALID = "SESSION_VALID"

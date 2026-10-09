from api.core.responses.codes.base import BaseCode


class HealthSuccessCodes(BaseCode, prefix="HEALTH"):
    OK = "OK"

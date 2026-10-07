import hashlib
import hmac
import secrets

from api.core.config import settings


def hash_token(token: str) -> str:
    return hmac.new(
        settings.AUTH.TOKEN_SECRET.encode(),
        token.encode(),
        hashlib.sha256,
    ).hexdigest()


def create_token() -> tuple[str, str]:
    token: str = secrets.token_urlsafe(32)
    token_hash: str = hash_token(token)
    return token, token_hash

import redis
import redis.asyncio as aioredis

from api.core.config import settings

async_redis = aioredis.from_url(
    settings.REDIS.URL, encoding="utf-8", decode_responses=True, max_connections=1
)

sync_redis = redis.from_url(settings.REDIS.URL, decode_responses=True)

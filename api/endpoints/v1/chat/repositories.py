import json

from api.constants.cache import CacheChannels
from api.core.redis import async_redis


class ChatRepository:
    def __init__(self, conversation_id: str):
        self.conversation_id = conversation_id

    async def get_history(self):
        data = await async_redis.get(
            f"{CacheChannels.CHAT}:{self.conversation_id}"
        )

        if data is None:
            return []

        return json.loads(data)

    async def save_history(self, messages: list[dict[str, str]]):
        await async_redis.set(
            f"{CacheChannels.CHAT}:{self.conversation_id}",
            json.dumps(messages, ensure_ascii=False),
        )
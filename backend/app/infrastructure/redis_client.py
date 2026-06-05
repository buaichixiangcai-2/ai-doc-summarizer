"""Redis 客户端管理"""

import redis.asyncio as aioredis
from app.config import get_settings


class RedisManager:
    def __init__(self):
        self._redis: aioredis.Redis | None = None

    async def connect(self):
        settings = get_settings()
        self._redis = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )

    async def disconnect(self):
        if self._redis:
            await self._redis.close()

    @property
    def client(self) -> aioredis.Redis:
        if not self._redis:
            raise RuntimeError("Redis 未连接，请先调用 connect()")
        return self._redis


redis_manager = RedisManager()


async def get_redis() -> aioredis.Redis:
    """依赖注入：获取 Redis 客户端"""
    return redis_manager.client

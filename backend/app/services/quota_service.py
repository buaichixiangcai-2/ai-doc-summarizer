"""配额与限流服务"""

import time
import uuid
from fastapi import HTTPException
import redis.asyncio as aioredis

from app.config import get_settings


class QuotaService:
    def __init__(self, redis_client: aioredis.Redis):
        self.redis = redis_client

    async def check_quota(self, user_id: int) -> bool:
        """检查每日配额，超限抛出 429"""
        settings = get_settings()
        from datetime import date
        key = f"quota:{user_id}:{date.today()}"
        count = await self.redis.incr(key)
        if count == 1:
            await self.redis.expire(key, 86400)
        if count > settings.DEFAULT_DAILY_QUOTA:
            raise HTTPException(status_code=429, detail="今日调用配额已耗尽")
        return True

    async def check_rate_limit(self, api_key_id: int) -> bool:
        """滑动窗口限流，超限抛出 429"""
        settings = get_settings()
        key = f"rate_limit:{api_key_id}"
        now_ms = int(time.time() * 1000)
        window_ms = 1000  # 1 秒窗口
        member = f"{now_ms}:{uuid.uuid4().hex[:8]}"

        pipe = self.redis.pipeline()
        pipe.zadd(key, {member: now_ms})
        pipe.zremrangebyscore(key, 0, now_ms - window_ms)
        pipe.zcard(key)
        pipe.expire(key, 1)
        results = await pipe.execute()

        current_count = results[2]
        if current_count > settings.DEFAULT_RATE_LIMIT_QPS:
            # 移除刚添加的
            await self.redis.zrem(key, member)
            raise HTTPException(status_code=429, detail="请求频率超限")
        return True

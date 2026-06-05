"""用量日志数据访问层"""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.usage_log import UsageLog


class UsageLogRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, **kwargs) -> UsageLog:
        log = UsageLog(**kwargs)
        self.db.add(log)
        await self.db.flush()
        return log

    async def get_user_stats(self, user_id: int, start_date: str = None, end_date: str = None) -> dict:
        query = select(UsageLog).where(UsageLog.user_id == user_id)
        result = await self.db.execute(query)
        logs = list(result.scalars().all())
        return {
            "total_calls": len(logs),
            "total_prompt_tokens": sum(l.prompt_tokens for l in logs),
            "total_completion_tokens": sum(l.completion_tokens for l in logs),
        }

    async def get_system_stats(self) -> dict:
        result = await self.db.execute(select(UsageLog))
        logs = list(result.scalars().all())
        total = len(logs)
        success = sum(1 for l in logs if l.status == 0)
        return {
            "total_calls": total,
            "success_rate": round(success / total, 3) if total > 0 else 0,
            "avg_duration_ms": round(sum(l.duration_ms for l in logs) / total) if total > 0 else 0,
            "total_prompt_tokens": sum(l.prompt_tokens for l in logs),
            "total_completion_tokens": sum(l.completion_tokens for l in logs),
        }

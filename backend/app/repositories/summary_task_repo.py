"""摘要任务数据访问层"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.summary_task import SummaryTask


class SummaryTaskRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, **kwargs) -> SummaryTask:
        task = SummaryTask(**kwargs)
        self.db.add(task)
        await self.db.flush()
        await self.db.refresh(task)
        return task

    async def get_by_id(self, task_id: int) -> SummaryTask | None:
        return await self.db.get(SummaryTask, task_id)

    async def update_result(self, task_id: int, status: int, **kwargs):
        task = await self.get_by_id(task_id)
        if task:
            task.status = status
            for k, v in kwargs.items():
                setattr(task, k, v)

    async def list_user_tasks(
        self, user_id: int, page: int = 1, page_size: int = 20, **filters
    ) -> tuple[list[SummaryTask], int]:
        query = select(SummaryTask).where(SummaryTask.user_id == user_id)
        if filters.get("document_id"):
            query = query.where(SummaryTask.document_id == filters["document_id"])
        if filters.get("mode"):
            query = query.where(SummaryTask.mode == filters["mode"])
        if filters.get("status") is not None:
            query = query.where(SummaryTask.status == filters["status"])
        count_result = await self.db.execute(query)
        total = len(count_result.scalars().all())
        offset = (page - 1) * page_size
        result = await self.db.execute(
            query.order_by(SummaryTask.created_at.desc()).offset(offset).limit(page_size)
        )
        return list(result.scalars().all()), total

"""模板数据访问层"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.summary_template import SummaryTemplate


class TemplateRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, **kwargs) -> SummaryTemplate:
        tpl = SummaryTemplate(**kwargs)
        self.db.add(tpl)
        await self.db.flush()
        await self.db.refresh(tpl)
        return tpl

    async def get_by_id(self, tpl_id: int) -> SummaryTemplate | None:
        return await self.db.get(SummaryTemplate, tpl_id)

    async def get_by_mode(self, mode: str) -> SummaryTemplate | None:
        result = await self.db.execute(
            select(SummaryTemplate).where(SummaryTemplate.mode == mode, SummaryTemplate.is_builtin == 1)
        )
        return result.scalar_one_or_none()

    async def list_all(self) -> list[SummaryTemplate]:
        result = await self.db.execute(select(SummaryTemplate).order_by(SummaryTemplate.id))
        return list(result.scalars().all())

    async def update(self, tpl_id: int, **kwargs):
        tpl = await self.get_by_id(tpl_id)
        if tpl:
            for k, v in kwargs.items():
                setattr(tpl, k, v)

    async def delete(self, tpl_id: int):
        tpl = await self.get_by_id(tpl_id)
        if tpl and not tpl.is_builtin:
            await self.db.delete(tpl)

"""模板服务"""

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.template_repo import TemplateRepository


class TemplateService:
    def __init__(self, db: AsyncSession):
        self.tpl_repo = TemplateRepository(db)

    async def create(self, name: str, mode: str, prompt_template: str, description: str = None) -> dict:
        tpl = await self.tpl_repo.create(name=name, mode=mode, prompt_template=prompt_template, description=description)
        return self._to_dict(tpl)

    async def list_all(self) -> list[dict]:
        tpls = await self.tpl_repo.list_all()
        return [self._to_dict(t) for t in tpls]

    async def update(self, tpl_id: int, **kwargs):
        tpl = await self.tpl_repo.get_by_id(tpl_id)
        if not tpl:
            raise HTTPException(status_code=404, detail="模板不存在")
        await self.tpl_repo.update(tpl_id, **{k: v for k, v in kwargs.items() if v is not None})

    async def delete(self, tpl_id: int):
        tpl = await self.tpl_repo.get_by_id(tpl_id)
        if not tpl:
            raise HTTPException(status_code=404, detail="模板不存在")
        if tpl.is_builtin:
            raise HTTPException(status_code=400, detail="系统内置模板不可删除")
        await self.tpl_repo.delete(tpl_id)

    def _to_dict(self, tpl) -> dict:
        return {
            "id": tpl.id,
            "name": tpl.name,
            "mode": tpl.mode,
            "prompt_template": tpl.prompt_template,
            "description": tpl.description,
            "is_builtin": tpl.is_builtin,
            "created_at": str(tpl.created_at),
        }

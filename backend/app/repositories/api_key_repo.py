"""API Key 数据访问层"""

from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.api_key import ApiKey


class ApiKeyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: int, access_key: str, secret_hash: str) -> ApiKey:
        key = ApiKey(user_id=user_id, access_key=access_key, secret_hash=secret_hash)
        self.db.add(key)
        await self.db.flush()
        await self.db.refresh(key)
        return key

    async def get_by_id(self, key_id: int) -> ApiKey | None:
        return await self.db.get(ApiKey, key_id)

    async def get_by_access_key(self, access_key: str) -> ApiKey | None:
        result = await self.db.execute(select(ApiKey).where(ApiKey.access_key == access_key))
        return result.scalar_one_or_none()

    async def list_user_keys(self, user_id: int) -> list[ApiKey]:
        result = await self.db.execute(
            select(ApiKey).where(ApiKey.user_id == user_id).order_by(ApiKey.created_at.desc())
        )
        return list(result.scalars().all())

    async def revoke(self, key_id: int):
        key = await self.get_by_id(key_id)
        if key:
            key.status = 1

    async def update_last_used(self, key_id: int):
        key = await self.get_by_id(key_id)
        if key:
            key.last_used_at = datetime.utcnow()

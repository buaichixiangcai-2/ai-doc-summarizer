"""用户数据访问层"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, username: str, password_hash: str, role: str = "user") -> User:
        user = User(username=username, password_hash=password_hash, role=role)
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.db.get(User, user_id)

    async def get_by_username(self, username: str) -> User | None:
        result = await self.db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def update_password(self, user_id: int, password_hash: str):
        user = await self.get_by_id(user_id)
        if user:
            user.password_hash = password_hash

    async def set_disabled(self, user_id: int, is_disabled: int):
        user = await self.get_by_id(user_id)
        if user:
            user.is_disabled = is_disabled

    async def list_users(self, page: int = 1, page_size: int = 20) -> tuple[list[User], int]:
        count_result = await self.db.execute(select(User))
        total = len(count_result.scalars().all())
        offset = (page - 1) * page_size
        result = await self.db.execute(
            select(User).order_by(User.created_at.desc()).offset(offset).limit(page_size)
        )
        return list(result.scalars().all()), total

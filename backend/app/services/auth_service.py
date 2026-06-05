"""认证服务"""

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_repo import UserRepository
from app.utils.security import hash_password, verify_password, create_access_token, decode_access_token


class AuthService:
    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)

    async def register(self, username: str, password: str) -> dict:
        existing = await self.user_repo.get_by_username(username)
        if existing:
            raise HTTPException(status_code=409, detail="用户名已存在")
        pwd_hash = hash_password(password)
        user = await self.user_repo.create(username=username, password_hash=pwd_hash)
        return {"id": user.id, "username": user.username, "created_at": str(user.created_at)}

    async def login(self, username: str, password: str) -> dict:
        user = await self.user_repo.get_by_username(username)
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        if user.is_disabled:
            raise HTTPException(status_code=403, detail="账号已被禁用")
        token = create_access_token(user.id, user.username, user.role)
        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": 86400,
            "user": {"id": user.id, "username": user.username, "role": user.role},
        }

    async def get_user_info(self, user_id: int) -> dict:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "daily_quota": user.daily_quota,
            "created_at": str(user.created_at),
        }

    async def change_password(self, user_id: int, old_password: str, new_password: str):
        user = await self.user_repo.get_by_id(user_id)
        if not user or not verify_password(old_password, user.password_hash):
            raise HTTPException(status_code=400, detail="旧密码错误")
        await self.user_repo.update_password(user_id, hash_password(new_password))

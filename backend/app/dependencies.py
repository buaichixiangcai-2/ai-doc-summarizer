"""公共依赖注入"""

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.utils.security import decode_access_token
from app.repositories.user_repo import UserRepository

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """从 JWT Token 解析当前用户"""
    if not credentials:
        raise HTTPException(status_code=401, detail="未提供认证凭据")
    try:
        payload = decode_access_token(credentials.credentials)
    except Exception:
        raise HTTPException(status_code=401, detail="Token 过期或无效")
    user_id = int(payload.get("sub", 0))
    if not user_id:
        raise HTTPException(status_code=401, detail="无效的 Token")
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(user_id)
    if not user or user.is_disabled:
        raise HTTPException(status_code=403, detail="账号不可用")
    return {"id": user.id, "username": user.username, "role": user.role}


async def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """要求管理员权限"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user

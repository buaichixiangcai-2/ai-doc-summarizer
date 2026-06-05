"""API Key 相关 Pydantic 模型"""

from pydantic import BaseModel


class ApiKeyCreateResponse(BaseModel):
    id: int
    access_key: str
    secret: str
    created_at: str


class ApiKeyResponse(BaseModel):
    id: int
    access_key: str
    status: int
    last_used_at: str | None = None
    created_at: str

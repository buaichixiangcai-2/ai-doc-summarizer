"""管理后台相关 Pydantic 模型"""

from pydantic import BaseModel, Field


class UserStatusUpdate(BaseModel):
    is_disabled: int = Field(..., ge=0, le=1)


class TemplateCreateRequest(BaseModel):
    name: str
    mode: str
    prompt_template: str
    description: str | None = None


class TemplateUpdateRequest(BaseModel):
    name: str | None = None
    mode: str | None = None
    prompt_template: str | None = None
    description: str | None = None


class ModelConfigUpdate(BaseModel):
    model_turbo: str | None = None
    model_long: str | None = None
    temperature: float | None = None
    max_tokens: int | None = None
    map_reduce_threshold: int | None = None

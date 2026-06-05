"""管理后台路由"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.admin import UserStatusUpdate, TemplateCreateRequest, TemplateUpdateRequest, ModelConfigUpdate
from app.repositories.user_repo import UserRepository
from app.repositories.usage_log_repo import UsageLogRepository
from app.services.template_service import TemplateService
from app.dependencies import require_admin

router = APIRouter()


# ── 用户管理 ──

@router.get("/users")
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    repo = UserRepository(db)
    users, total = await repo.list_users(page, page_size)
    items = [
        {
            "id": u.id, "username": u.username, "email": u.email,
            "role": u.role, "daily_quota": u.daily_quota,
            "is_disabled": u.is_disabled, "created_at": str(u.created_at),
        }
        for u in users
    ]
    return {"code": 200, "message": "success", "data": {
        "items": items, "total": total, "page": page, "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }}


@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: int, req: UserStatusUpdate,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    repo = UserRepository(db)
    await repo.set_disabled(user_id, req.is_disabled)
    return {"code": 200, "message": "用户状态已更新"}


# ── 模板管理 ──

@router.get("/templates")
async def list_templates(admin: dict = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    service = TemplateService(db)
    result = await service.list_all()
    return {"code": 200, "message": "success", "data": result}


@router.post("/templates", status_code=201)
async def create_template(
    req: TemplateCreateRequest,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = TemplateService(db)
    result = await service.create(req.name, req.mode, req.prompt_template, req.description)
    return {"code": 201, "message": "模板创建成功", "data": result}


@router.put("/templates/{tpl_id}")
async def update_template(
    tpl_id: int, req: TemplateUpdateRequest,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = TemplateService(db)
    await service.update(tpl_id, name=req.name, mode=req.mode, prompt_template=req.prompt_template, description=req.description)
    return {"code": 200, "message": "模板更新成功"}


@router.delete("/templates/{tpl_id}")
async def delete_template(
    tpl_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = TemplateService(db)
    await service.delete(tpl_id)
    return {"code": 200, "message": "模板已删除"}


# ── 模型配置 ──

MODEL_CONFIG = {
    "model_turbo": "qwen-turbo",
    "model_long": "qwen-long",
    "temperature": 0.3,
    "max_tokens": 4096,
    "map_reduce_threshold": 4000,
}


@router.get("/model-config")
async def get_model_config(admin: dict = Depends(require_admin)):
    return {"code": 200, "message": "success", "data": MODEL_CONFIG}


@router.put("/model-config")
async def update_model_config(req: ModelConfigUpdate, admin: dict = Depends(require_admin)):
    for k, v in req.model_dump(exclude_none=True).items():
        MODEL_CONFIG[k] = v
    return {"code": 200, "message": "模型配置已更新", "data": MODEL_CONFIG}


# ── 调用大盘 ──

@router.get("/dashboard/overview")
async def dashboard_overview(admin: dict = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    repo = UsageLogRepository(db)
    result = await repo.get_system_stats()
    return {"code": 200, "message": "success", "data": result}


@router.get("/dashboard/trend")
async def dashboard_trend(admin: dict = Depends(require_admin)):
    return {"code": 200, "message": "success", "data": {"items": []}}

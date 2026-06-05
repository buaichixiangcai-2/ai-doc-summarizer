"""API Key 管理路由"""

import json
from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.summary import ApiSummarizeRequest
from app.services.api_key_service import ApiKeyService
from app.services.summary_service import SummaryService
from app.services.quota_service import QuotaService
from app.infrastructure.redis_client import get_redis
from app.dependencies import get_current_user

router = APIRouter()


def _sse_format(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/keys", status_code=201)
async def create_api_key(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ApiKeyService(db)
    result = await service.create_key(current_user["id"])
    return {"code": 201, "message": "API Key 创建成功，请妥善保管，仅展示一次", "data": result}


@router.get("/keys")
async def list_api_keys(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ApiKeyService(db)
    result = await service.list_keys(current_user["id"])
    return {"code": 200, "message": "success", "data": result}


@router.delete("/keys/{key_id}")
async def revoke_api_key(
    key_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ApiKeyService(db)
    await service.revoke_key(key_id, current_user["id"])
    return {"code": 200, "message": "API Key 已吊销"}


@router.post("/summarize")
async def api_summarize(
    req: ApiSummarizeRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    # 验证 API Key 签名
    access_key = request.headers.get("X-Access-Key", "")
    timestamp = request.headers.get("X-Timestamp", "")
    signature = request.headers.get("X-Signature", "")

    if not all([access_key, timestamp, signature]):
        return {"error": {"code": "AUTH_001", "message": "缺少认证凭据"}}, 401

    api_key_service = ApiKeyService(db)
    key_info = await api_key_service.verify(access_key, timestamp, signature)

    # 配额与限流检查
    redis = await get_redis()
    quota = QuotaService(redis)
    await quota.check_quota(key_info["user_id"])
    await quota.check_rate_limit(key_info["key_id"])

    # 生成摘要
    summary_service = SummaryService(db)
    params = {
        "length": req.length,
        "style": req.style,
        "audience": req.audience,
        "language": req.language,
    }

    if req.document_id:
        if req.stream:
            async def event_generator():
                async for event in summary_service.generate_stream(
                    key_info["user_id"], req.document_id, req.mode, "api", **params
                ):
                    yield _sse_format(event["event"], event["data"])

            return StreamingResponse(
                event_generator(),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )
        else:
            result = await summary_service.generate(
                key_info["user_id"], req.document_id, req.mode, "api", **params
            )
            return {"code": 200, "message": "success", "data": result}
    else:
        return {"error": {"code": "DOC_003", "message": "请提供 document_id"}}

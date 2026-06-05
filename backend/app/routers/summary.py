"""摘要生成路由"""

import json
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.summary import SummaryGenerateRequest
from app.services.summary_service import SummaryService
from app.dependencies import get_current_user

router = APIRouter()


def _sse_format(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/generate")
async def generate_summary(
    req: SummaryGenerateRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = SummaryService(db)
    params = {
        "length": req.length,
        "style": req.style,
        "audience": req.audience,
        "focus_topics": req.focus_topics,
        "language": req.language,
        "template_id": req.template_id,
    }

    if req.stream:
        async def event_generator():
            async for event in service.generate_stream(
                current_user["id"], req.document_id, req.mode, "web", **params
            ):
                yield _sse_format(event["event"], event["data"])

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )
    else:
        result = await service.generate(
            current_user["id"], req.document_id, req.mode, "web", **params
        )
        return {"code": 200, "message": "success", "data": result}


@router.get("/tasks")
async def list_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    document_id: int | None = Query(None),
    mode: str | None = Query(None),
    status: int | None = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = SummaryService(db)
    result = await service.list_tasks(
        current_user["id"], page, page_size,
        document_id=document_id, mode=mode, status=status,
    )
    return {"code": 200, "message": "success", "data": result}


@router.get("/tasks/{task_id}")
async def get_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = SummaryService(db)
    result = await service.get_task(task_id, current_user["id"])
    return {"code": 200, "message": "success", "data": result}

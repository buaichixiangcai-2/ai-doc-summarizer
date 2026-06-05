"""文档管理路由"""

from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.config import get_settings
from app.services.document_service import DocumentService
from app.dependencies import get_current_user

router = APIRouter()


@router.post("/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    settings = get_settings()
    result = await service.upload(current_user["id"], file, settings.MAX_FILE_SIZE_MB)
    return {"code": 201, "message": "上传成功，正在解析", "data": result}


@router.get("")
async def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: int | None = Query(None),
    keyword: str | None = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    result = await service.list_documents(
        current_user["id"], page, page_size, status=status, keyword=keyword
    )
    return {"code": 200, "message": "success", "data": result}


@router.get("/{doc_id}")
async def get_document(
    doc_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    result = await service.get_document(doc_id, current_user["id"])
    return {"code": 200, "message": "success", "data": result}


@router.get("/{doc_id}/preview")
async def preview_document(
    doc_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    result = await service.preview(doc_id, current_user["id"])
    return {"code": 200, "message": "success", "data": result}


@router.delete("/{doc_id}")
async def delete_document(
    doc_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DocumentService(db)
    await service.delete_document(doc_id, current_user["id"])
    return {"code": 200, "message": "文档已删除"}

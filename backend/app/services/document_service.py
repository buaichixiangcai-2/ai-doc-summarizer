"""文档服务"""

import os
from fastapi import HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.document_repo import DocumentRepository
from app.infrastructure.doc_parser import DocParser, estimate_tokens
from app.infrastructure.file_storage import file_storage
from app.utils.logger import logger


class DocumentService:
    def __init__(self, db: AsyncSession):
        self.doc_repo = DocumentRepository(db)

    async def upload(self, user_id: int, file: UploadFile, max_size_mb: int = 20) -> dict:
        # 校验格式
        file_type = DocParser.get_file_type(file.filename)
        if not file_type:
            raise HTTPException(status_code=400, error_code="DOC_001", detail="不支持的文件格式")

        # 读取文件内容
        content = await file.read()
        if len(content) > max_size_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail="文件大小超过限制")

        # 创建文档记录
        doc = await self.doc_repo.create(
            user_id=user_id,
            filename=file.filename,
            file_type=file_type,
            file_size=len(content),
            file_path="",
            status=0,
        )

        # 保存文件
        file_path = file_storage.save_file(user_id, doc.id, file.filename, content)
        await self.doc_repo.update_status(doc.id, 0)  # 保持解析中状态

        # 解析文档
        try:
            result = DocParser.parse(file_path, file_type)
            await self.doc_repo.update_status(
                doc.id, 1,
                file_path=file_path,
                page_count=result["page_count"],
                char_count=result["char_count"],
                token_count=result["token_count"],
            )
            logger.info(f"文档解析成功: {doc.id}, tokens={result['token_count']}")
        except Exception as e:
            logger.error(f"文档解析失败: {doc.id}, error={e}")
            await self.doc_repo.update_status(doc.id, 2, file_path=file_path, error_msg=str(e))

        doc = await self.doc_repo.get_by_id(doc.id)
        return self._doc_to_dict(doc)

    async def get_document(self, doc_id: int, user_id: int) -> dict:
        doc = await self.doc_repo.get_user_doc(doc_id, user_id)
        if not doc:
            raise HTTPException(status_code=404, detail="文档不存在")
        return self._doc_to_dict(doc, include_path=True)

    async def list_documents(self, user_id: int, page: int = 1, page_size: int = 20, **filters) -> dict:
        docs, total = await self.doc_repo.list_user_docs(user_id, page, page_size, **filters)
        return {
            "items": [self._doc_to_dict(d) for d in docs],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
        }

    async def preview(self, doc_id: int, user_id: int) -> dict:
        doc = await self.doc_repo.get_user_doc(doc_id, user_id)
        if not doc:
            raise HTTPException(status_code=404, detail="文档不存在")
        if doc.status != 1:
            raise HTTPException(status_code=422, detail="文档未就绪")
        try:
            result = DocParser.parse(doc.file_path, doc.file_type)
            preview_text = result["text"][:2000]
        except Exception:
            preview_text = "(预览失败)"
        return {
            "id": doc.id,
            "filename": doc.filename,
            "preview": preview_text,
            "char_count": doc.char_count,
            "preview_length": len(preview_text),
        }

    async def delete_document(self, doc_id: int, user_id: int):
        doc = await self.doc_repo.get_user_doc(doc_id, user_id)
        if not doc:
            raise HTTPException(status_code=404, detail="文档不存在")
        file_storage.delete_file(doc.file_path)
        await self.doc_repo.delete(doc.id)

    def _doc_to_dict(self, doc, include_path: bool = False) -> dict:
        d = {
            "id": doc.id,
            "filename": doc.filename,
            "file_type": doc.file_type,
            "file_size": doc.file_size,
            "page_count": doc.page_count,
            "char_count": doc.char_count,
            "token_count": doc.token_count,
            "status": doc.status,
            "error_msg": doc.error_msg,
            "created_at": str(doc.created_at),
        }
        if include_path:
            d["file_path"] = doc.file_path
        return d

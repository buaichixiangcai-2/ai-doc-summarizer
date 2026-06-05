"""文档数据访问层"""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document


class DocumentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, **kwargs) -> Document:
        doc = Document(**kwargs)
        self.db.add(doc)
        await self.db.flush()
        await self.db.refresh(doc)
        return doc

    async def get_by_id(self, doc_id: int) -> Document | None:
        return await self.db.get(Document, doc_id)

    async def get_user_doc(self, doc_id: int, user_id: int) -> Document | None:
        result = await self.db.execute(
            select(Document).where(Document.id == doc_id, Document.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def update_status(self, doc_id: int, status: int, **kwargs):
        doc = await self.get_by_id(doc_id)
        if doc:
            doc.status = status
            for k, v in kwargs.items():
                setattr(doc, k, v)

    async def delete(self, doc_id: int):
        doc = await self.get_by_id(doc_id)
        if doc:
            await self.db.delete(doc)

    async def list_user_docs(
        self, user_id: int, page: int = 1, page_size: int = 20, status: int | None = None, keyword: str | None = None
    ) -> tuple[list[Document], int]:
        query = select(Document).where(Document.user_id == user_id)
        if status is not None:
            query = query.where(Document.status == status)
        if keyword:
            query = query.where(Document.filename.ilike(f"%{keyword}%"))
        count_result = await self.db.execute(query)
        total = len(count_result.scalars().all())
        offset = (page - 1) * page_size
        result = await self.db.execute(
            query.order_by(Document.created_at.desc()).offset(offset).limit(page_size)
        )
        return list(result.scalars().all()), total

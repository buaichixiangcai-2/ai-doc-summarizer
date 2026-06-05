"""文档相关 Pydantic 模型"""

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    page_count: int | None = None
    char_count: int
    token_count: int
    status: int
    error_msg: str | None = None
    created_at: str


class DocumentPreviewResponse(BaseModel):
    id: int
    filename: str
    preview: str
    char_count: int
    preview_length: int

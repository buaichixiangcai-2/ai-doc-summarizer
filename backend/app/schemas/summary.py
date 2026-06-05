"""摘要相关 Pydantic 模型"""

from pydantic import BaseModel, Field


class SummaryGenerateRequest(BaseModel):
    document_id: int
    mode: str = Field(..., pattern=r"^(one_sentence|key_points|structured|mindmap)$")
    length: str = Field(default="medium", pattern=r"^(short|medium|long)$")
    style: str = Field(default="formal", pattern=r"^(formal|casual|academic|marketing)$")
    audience: str = Field(default="general", pattern=r"^(general|exec|tech|customer)$")
    focus_topics: list[str] | None = None
    language: str = Field(default="zh", pattern=r"^(zh|en)$")
    stream: bool = True
    template_id: int | None = None


class ApiSummarizeRequest(BaseModel):
    content: str | None = None
    document_id: int | None = None
    mode: str = Field(..., pattern=r"^(one_sentence|key_points|structured|mindmap)$")
    length: str = Field(default="medium", pattern=r"^(short|medium|long)$")
    style: str = Field(default="formal", pattern=r"^(formal|casual|academic|marketing)$")
    audience: str = Field(default="general", pattern=r"^(general|exec|tech|customer)$")
    language: str = Field(default="zh", pattern=r"^(zh|en)$")
    stream: bool = False

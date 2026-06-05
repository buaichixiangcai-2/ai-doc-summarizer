"""摘要任务模型"""

from datetime import datetime
from sqlalchemy import BigInteger, String, Integer, SmallInteger, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class SummaryTask(Base):
    __tablename__ = "summary_tasks"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    document_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("documents.id"), nullable=False)
    mode: Mapped[str] = mapped_column(String(32), nullable=False)
    length: Mapped[str] = mapped_column(String(16), nullable=False, default="medium")
    style: Mapped[str] = mapped_column(String(16), nullable=False, default="formal")
    audience: Mapped[str] = mapped_column(String(16), nullable=False, default="general")
    focus_topics: Mapped[dict | None] = mapped_column(JSON, default=None)
    language: Mapped[str] = mapped_column(String(8), nullable=False, default="zh")
    template_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("summary_templates.id"), default=None)
    status: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    result: Mapped[str | None] = mapped_column(Text, default=None)
    prompt_tokens: Mapped[int | None] = mapped_column(Integer, default=None)
    completion_tokens: Mapped[int | None] = mapped_column(Integer, default=None)
    duration_ms: Mapped[int | None] = mapped_column(Integer, default=None)
    error_msg: Mapped[str | None] = mapped_column(String(512), default=None)
    channel: Mapped[str] = mapped_column(String(16), nullable=False, default="web")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

"""摘要生成服务 - 核心业务"""

import json
import time
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.summary_task_repo import SummaryTaskRepository
from app.repositories.document_repo import DocumentRepository
from app.repositories.template_repo import TemplateRepository
from app.repositories.usage_log_repo import UsageLogRepository
from app.infrastructure.llm_client import llm_client
from app.infrastructure.doc_parser import DocParser
from app.utils.logger import logger

# 内置 Prompt 模板
BUILTIN_PROMPTS = {
    "one_sentence": """你是一个专业的文档分析助手。请用一句话（100~200字）概括以下文档的核心主旨。
要求：{length}，{style}，{audience}，{focus_topics}，{language}
文档内容：
{document_text}""",

    "key_points": """你是一个专业的文档分析助手。请从以下文档中提取 3~8 个关键要点，以 bullet points 形式列出。
要求：{length}，{style}，{audience}，{focus_topics}，{language}
请严格以 JSON 格式输出：{{"key_points": ["要点1", "要点2", ...]}}
文档内容：
{document_text}""",

    "structured": """你是一个专业的文档分析助手。请对以下文档生成结构化摘要。
要求：{length}，{style}，{audience}，{focus_topics}，{language}
请严格以 JSON 格式输出，schema 如下：
{{"title": "文档标题", "summary": "总体摘要", "key_points": ["要点1", ...], "key_data": ["数据1", ...], "conclusion": "总结与建议"}}
文档内容：
{document_text}""",

    "mindmap": """你是一个专业的文档分析助手。请将以下文档内容整理为思维导图结构。
要求：{style}，{audience}，{focus_topics}，{language}
请严格以 JSON 格式输出：{{"name": "中心主题", "children": [{{"name": "子主题1", "children": [...]}}]}}
文档内容：
{document_text}""",
}

LENGTH_MAP = {"short": "200字以内", "medium": "约500字", "long": "1000~2000字"}
STYLE_MAP = {"formal": "正式严谨的语气", "casual": "通俗易懂的语气", "academic": "学术论文风格", "marketing": "营销文案风格"}
AUDIENCE_MAP = {"general": "面向通用读者", "exec": "面向企业管理层", "tech": "面向技术人员", "customer": "面向客户"}
LANG_MAP = {"zh": "请用中文输出", "en": "Please output in English"}


class SummaryService:
    def __init__(self, db: AsyncSession):
        self.task_repo = SummaryTaskRepository(db)
        self.doc_repo = DocumentRepository(db)
        self.tpl_repo = TemplateRepository(db)
        self.log_repo = UsageLogRepository(db)
        self.db = db

    def _build_prompt(self, text: str, mode: str, params: dict, template_id: int | None = None) -> str:
        """构造 Prompt"""
        prompt = BUILTIN_PROMPTS.get(mode, BUILTIN_PROMPTS["one_sentence"])
        focus = "无特定聚焦" if not params.get("focus_topics") else f"重点关注：{', '.join(params['focus_topics'])}"
        return prompt.format(
            document_text=text,
            length=LENGTH_MAP.get(params.get("length", "medium"), "约500字"),
            style=STYLE_MAP.get(params.get("style", "formal"), "正式严谨的语气"),
            audience=AUDIENCE_MAP.get(params.get("audience", "general"), "面向通用读者"),
            focus_topics=focus,
            language=LANG_MAP.get(params.get("language", "zh"), "请用中文输出"),
        )

    async def generate(self, user_id: int, document_id: int, mode: str, channel: str = "web", **params) -> dict:
        """同步生成摘要"""
        # 获取文档
        doc = await self.doc_repo.get_by_id(document_id)
        if not doc or doc.user_id != user_id:
            raise HTTPException(status_code=404, detail="文档不存在")
        if doc.status != 1:
            raise HTTPException(status_code=422, detail="文档未就绪")

        # 创建任务
        task = await self.task_repo.create(
            user_id=user_id,
            document_id=document_id,
            mode=mode,
            length=params.get("length", "medium"),
            style=params.get("style", "formal"),
            audience=params.get("audience", "general"),
            focus_topics=params.get("focus_topics"),
            language=params.get("language", "zh"),
            template_id=params.get("template_id"),
            channel=channel,
        )

        # 解析文档
        try:
            parsed = DocParser.parse(doc.file_path, doc.file_type)
        except Exception as e:
            await self.task_repo.update_result(task.id, 2, error_msg=str(e))
            raise HTTPException(status_code=422, detail="文档解析失败")

        # 构造 Prompt
        prompt = self._build_prompt(parsed["text"], mode, params, params.get("template_id"))

        # 调用 LLM
        try:
            result = await llm_client.generate(prompt, doc.token_count)
        except Exception as e:
            await self.task_repo.update_result(task.id, 2, error_msg=str(e))
            raise HTTPException(status_code=503, detail="大模型服务不可用")

        # 解析结果
        content = result["content"]
        if mode in ("key_points", "structured", "mindmap"):
            try:
                parsed_result = json.loads(content)
            except json.JSONDecodeError:
                parsed_result = {"raw": content}
        else:
            parsed_result = {"summary": content}

        # 更新任务
        await self.task_repo.update_result(
            task.id, 1,
            result=json.dumps(parsed_result, ensure_ascii=False),
            prompt_tokens=result["prompt_tokens"],
            completion_tokens=result["completion_tokens"],
            duration_ms=result["duration_ms"],
        )

        # 记录用量
        await self.log_repo.create(
            user_id=user_id,
            task_id=task.id,
            channel=channel,
            prompt_tokens=result["prompt_tokens"],
            completion_tokens=result["completion_tokens"],
            duration_ms=result["duration_ms"],
            status=0,
        )

        return {
            "task_id": task.id,
            "document_id": document_id,
            "mode": mode,
            "status": 1,
            "result": parsed_result,
            "usage": {
                "prompt_tokens": result["prompt_tokens"],
                "completion_tokens": result["completion_tokens"],
                "duration_ms": result["duration_ms"],
            },
            "created_at": str(task.created_at),
        }

    async def generate_stream(self, user_id: int, document_id: int, mode: str, channel: str = "web", **params):
        """流式生成摘要（SSE 生成器）"""
        # 获取文档
        doc = await self.doc_repo.get_by_id(document_id)
        if not doc or doc.user_id != user_id:
            yield {"event": "error", "data": {"code": "DOC_003", "message": "文档不存在"}}
            return
        if doc.status != 1:
            yield {"event": "error", "data": {"code": "DOC_004", "message": "文档未就绪"}}
            return

        # 创建任务
        task = await self.task_repo.create(
            user_id=user_id,
            document_id=document_id,
            mode=mode,
            length=params.get("length", "medium"),
            style=params.get("style", "formal"),
            audience=params.get("audience", "general"),
            focus_topics=params.get("focus_topics"),
            language=params.get("language", "zh"),
            template_id=params.get("template_id"),
            channel=channel,
        )

        yield {"event": "start", "data": {"task_id": task.id, "document_id": document_id, "mode": mode}}

        # 解析文档
        try:
            parsed = DocParser.parse(doc.file_path, doc.file_type)
        except Exception as e:
            await self.task_repo.update_result(task.id, 2, error_msg=str(e))
            yield {"event": "error", "data": {"code": "DOC_004", "message": "文档解析失败"}}
            return

        prompt = self._build_prompt(parsed["text"], mode, params, params.get("template_id"))

        # 流式调用 LLM
        full_content = ""
        try:
            async for chunk in llm_client.generate_stream(prompt, doc.token_count):
                if isinstance(chunk, dict):
                    if chunk.get("__done__"):
                        # 完成
                        parsed_result = self._parse_result(full_content, mode)
                        await self.task_repo.update_result(
                            task.id, 1,
                            result=json.dumps(parsed_result, ensure_ascii=False),
                            completion_tokens=chunk.get("completion_tokens", 0),
                            duration_ms=chunk.get("duration_ms", 0),
                        )
                        await self.log_repo.create(
                            user_id=user_id, task_id=task.id, channel=channel,
                            completion_tokens=chunk.get("completion_tokens", 0),
                            duration_ms=chunk.get("duration_ms", 0), status=0,
                        )
                        yield {
                            "event": "done",
                            "data": {
                                "task_id": task.id,
                                "usage": {
                                    "completion_tokens": chunk.get("completion_tokens", 0),
                                    "duration_ms": chunk.get("duration_ms", 0),
                                },
                            },
                        }
                    elif chunk.get("__error__"):
                        await self.task_repo.update_result(task.id, 2, error_msg=chunk["message"])
                        yield {"event": "error", "data": {"code": "SUM_003", "message": "模型调用失败"}}
                else:
                    full_content += chunk
                    yield {"event": "delta", "data": {"content": chunk}}
        except Exception as e:
            await self.task_repo.update_result(task.id, 2, error_msg=str(e))
            yield {"event": "error", "data": {"code": "SUM_003", "message": "模型调用失败"}}

    def _parse_result(self, content: str, mode: str) -> dict:
        if mode in ("key_points", "structured", "mindmap"):
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return {"raw": content}
        return {"summary": content}

    async def list_tasks(self, user_id: int, page: int = 1, page_size: int = 20, **filters) -> dict:
        tasks, total = await self.task_repo.list_user_tasks(user_id, page, page_size, **filters)
        items = []
        for t in tasks:
            item = {
                "id": t.id,
                "document_id": t.document_id,
                "mode": t.mode,
                "length": t.length,
                "style": t.style,
                "audience": t.audience,
                "status": t.status,
                "prompt_tokens": t.prompt_tokens,
                "completion_tokens": t.completion_tokens,
                "duration_ms": t.duration_ms,
                "created_at": str(t.created_at),
            }
            items.append(item)
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
        }

    async def get_task(self, task_id: int, user_id: int) -> dict:
        task = await self.task_repo.get_by_id(task_id)
        if not task or task.user_id != user_id:
            raise HTTPException(status_code=404, detail="任务不存在")
        result = None
        if task.result:
            try:
                result = json.loads(task.result)
            except json.JSONDecodeError:
                result = task.result
        return {
            "id": task.id,
            "user_id": task.user_id,
            "document_id": task.document_id,
            "mode": task.mode,
            "length": task.length,
            "style": task.style,
            "audience": task.audience,
            "focus_topics": task.focus_topics,
            "language": task.language,
            "template_id": task.template_id,
            "status": task.status,
            "result": result,
            "prompt_tokens": task.prompt_tokens,
            "completion_tokens": task.completion_tokens,
            "duration_ms": task.duration_ms,
            "channel": task.channel,
            "error_msg": task.error_msg,
            "created_at": str(task.created_at),
        }

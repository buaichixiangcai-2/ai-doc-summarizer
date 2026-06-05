"""DashScope / OpenAI 兼容 LLM 客户端"""

import time
from openai import AsyncOpenAI
from app.config import get_settings
from app.utils.logger import logger


class LLMClient:
    def __init__(self):
        self._client = None
        self._model_turbo = None
        self._model_long = None
        self._temperature = None
        self._max_tokens = None

    def _ensure_init(self):
        if self._client is None:
            settings = get_settings()
            self._client = AsyncOpenAI(
                api_key=settings.DASHSCOPE_API_KEY,
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            )
            self._model_turbo = settings.DASHSCOPE_MODEL_TURBO
            self._model_long = settings.DASHSCOPE_MODEL_LONG
            self._temperature = settings.DASHSCOPE_TEMPERATURE
            self._max_tokens = settings.DASHSCOPE_MAX_TOKENS

    def _pick_model(self, token_count: int) -> str:
        self._ensure_init()
        if token_count > 4000:
            return self._model_long
        return self._model_turbo

    async def generate(self, prompt: str, token_count: int = 0) -> dict:
        """同步生成（非流式）"""
        self._ensure_init()
        model = self._pick_model(token_count)
        start = time.time()
        try:
            resp = await self._client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self._temperature,
                max_tokens=self._max_tokens,
            )
            duration_ms = int((time.time() - start) * 1000)
            usage = resp.usage
            return {
                "content": resp.choices[0].message.content,
                "prompt_tokens": usage.prompt_tokens if usage else 0,
                "completion_tokens": usage.completion_tokens if usage else 0,
                "duration_ms": duration_ms,
                "model": model,
            }
        except Exception as e:
            logger.error(f"LLM 调用失败: {e}")
            raise

    async def generate_stream(self, prompt: str, token_count: int = 0):
        """流式生成（SSE）"""
        self._ensure_init()
        model = self._pick_model(token_count)
        start = time.time()
        total_completion = 0
        try:
            stream = await self._client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self._temperature,
                max_tokens=self._max_tokens,
                stream=True,
            )
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    total_completion += 1
                    yield content
            duration_ms = int((time.time() - start) * 1000)
            yield {"__done__": True, "completion_tokens": total_completion, "duration_ms": duration_ms, "model": model}
        except Exception as e:
            logger.error(f"LLM 流式调用失败: {e}")
            yield {"__error__": True, "message": str(e)}


llm_client = LLMClient()

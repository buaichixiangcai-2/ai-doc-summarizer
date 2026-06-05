"""AI 文档摘要生成器 - FastAPI 应用入口"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import json
import os

from app.config import get_settings
from app.infrastructure.redis_client import redis_manager
from app.routers import auth, documents, summary, api_keys, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    settings = get_settings()
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    await redis_manager.connect()
    yield
    # 关闭时
    await redis_manager.disconnect()


app = FastAPI(
    title="AI 文档摘要生成器",
    description="支持多格式、多模式、多粒度的智能文档摘要服务",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
settings = get_settings()
origins = json.loads(settings.CORS_ORIGINS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(documents.router, prefix="/api/documents", tags=["文档管理"])
app.include_router(summary.router, prefix="/api/summary", tags=["摘要生成"])
app.include_router(api_keys.router, prefix="/api/v1", tags=["API Key 管理"])
app.include_router(admin.router, prefix="/api/admin", tags=["管理后台"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}

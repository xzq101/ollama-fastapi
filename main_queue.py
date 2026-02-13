from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
from typing import Optional, List
import json
import asyncio

app = FastAPI(title="Ollama API Proxy")

# 队列配置
MAX_CONCURRENT_REQUESTS = 2  # 最多同时处理 2 个请求
request_semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
queue_stats = {
    "total_requests": 0,
    "active_requests": 0,
    "queued_requests": 0,
    "completed_requests": 0
}

# 允许跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ollama 本地地址
OLLAMA_BASE_URL = "http://localhost:11434"


class ChatRequest(BaseModel):
    model: str
    messages: List[dict]
    stream: Optional[bool] = False
    temperature: Optional[float] = 0.7


class GenerateRequest(BaseModel):
    model: str
    prompt: str
    stream: Optional[bool] = False
    temperature: Optional[float] = 0.7


@app.get("/")
async def root():
    """根路径，返回 API 信息"""
    return {
        "message": "Ollama FastAPI Proxy",
        "endpoints": {
            "/api/generate": "生成文本",
            "/api/chat": "对话接口",
            "/api/tags": "获取可用模型列表",
            "/api/pull": "拉取模型",
            "/api/queue/status": "查看队列状态",
        },
        "queue_config": {
            "max_concurrent": MAX_CONCURRENT_REQUESTS,
            "current_active": queue_stats["active_requests"],
            "current_queued": queue_stats["queued_requests"]
        }
    }


@app.get("/api/queue/status")
async def queue_status():
    """查看队列状态"""
    return {
        "max_concurrent_requests": MAX_CONCURRENT_REQUESTS,
        "active_requests": queue_stats["active_requests"],
        "queued_requests": queue_stats["queued_requests"],
        "total_requests": queue_stats["total_requests"],
        "completed_requests": queue_stats["completed_requests"]
    }


@app.get("/api/tags")
async def list_models():
    """获取本地可用的模型列表"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模型列表失败: {str(e)}")


@app.post("/api/generate")
async def generate(request: GenerateRequest):
    """生成文本接口（带队列管理）"""
    queue_stats["total_requests"] += 1
    queue_stats["queued_requests"] += 1

    try:
        # 等待队列（如果超过并发限制）
        async with request_semaphore:
            queue_stats["queued_requests"] -= 1
            queue_stats["active_requests"] += 1

            try:
                async with httpx.AsyncClient(timeout=300.0) as client:
                    response = await client.post(
                        f"{OLLAMA_BASE_URL}/api/generate",
                        json={
                            "model": request.model,
                            "prompt": request.prompt,
                            "stream": request.stream,
                            "options": {"temperature": request.temperature}
                        }
                    )
                    return response.json()
            finally:
                queue_stats["active_requests"] -= 1
                queue_stats["completed_requests"] += 1
    except Exception as e:
        queue_stats["queued_requests"] -= 1
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """对话接口（带队列管理）"""
    queue_stats["total_requests"] += 1
    queue_stats["queued_requests"] += 1

    try:
        # 等待队列（如果超过并发限制）
        async with request_semaphore:
            queue_stats["queued_requests"] -= 1
            queue_stats["active_requests"] += 1

            try:
                async with httpx.AsyncClient(timeout=300.0) as client:
                    response = await client.post(
                        f"{OLLAMA_BASE_URL}/api/chat",
                        json={
                            "model": request.model,
                            "messages": request.messages,
                            "stream": request.stream,
                            "options": {"temperature": request.temperature}
                        }
                    )
                    return response.json()
            finally:
                queue_stats["active_requests"] -= 1
                queue_stats["completed_requests"] += 1
    except Exception as e:
        queue_stats["queued_requests"] -= 1
        raise HTTPException(status_code=500, detail=f"对话失败: {str(e)}")


@app.post("/api/pull")
async def pull_model(model: str):
    """拉取模型"""
    try:
        async with httpx.AsyncClient(timeout=600.0) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/pull",
                json={"name": model}
            )
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"拉取模型失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

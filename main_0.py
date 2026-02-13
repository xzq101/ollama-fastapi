from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
from typing import Optional, List
import json

app = FastAPI(title="Ollama API Proxy")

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
        }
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
    """生成文本接口"""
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
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """对话接口"""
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
    except Exception as e:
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

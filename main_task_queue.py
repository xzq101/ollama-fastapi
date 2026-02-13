"""
任务队列模式的 API
支持异步任务、排队状态查询、任务取消
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
from typing import Optional, List, Dict
import asyncio
import uuid
from datetime import datetime

app = FastAPI(title="Ollama API Proxy - Task Queue Mode")

# 跨域配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ollama 配置
OLLAMA_BASE_URL = "http://localhost:11434"
MAX_CONCURRENT_REQUESTS = 2

# 任务存储
tasks: Dict[str, dict] = {}
task_queue = asyncio.Queue()
request_semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)


class ChatRequest(BaseModel):
    model: str
    messages: List[dict]
    temperature: Optional[float] = 0.7


class TaskResponse(BaseModel):
    task_id: str
    status: str  # queued, processing, completed, failed
    message: str


@app.on_event("startup")
async def startup_event():
    """启动后台任务处理器"""
    asyncio.create_task(process_tasks())


async def process_tasks():
    """后台任务处理循环"""
    while True:
        task_id = await task_queue.get()

        if task_id in tasks:
            task = tasks[task_id]

            async with request_semaphore:
                task['status'] = 'processing'
                task['started_at'] = datetime.now().isoformat()

                try:
                    async with httpx.AsyncClient(timeout=300.0) as client:
                        response = await client.post(
                            f"{OLLAMA_BASE_URL}/api/chat",
                            json={
                                "model": task['request']['model'],
                                "messages": task['request']['messages'],
                                "stream": False,
                                "options": {"temperature": task['request'].get('temperature', 0.7)}
                            }
                        )

                        task['status'] = 'completed'
                        task['result'] = response.json()
                        task['completed_at'] = datetime.now().isoformat()

                except Exception as e:
                    task['status'] = 'failed'
                    task['error'] = str(e)
                    task['completed_at'] = datetime.now().isoformat()


@app.post("/api/chat/async", response_model=TaskResponse)
async def chat_async(request: ChatRequest):
    """异步对话接口 - 立即返回任务 ID"""

    # 生成任务 ID
    task_id = str(uuid.uuid4())

    # 创建任务
    tasks[task_id] = {
        'id': task_id,
        'status': 'queued',
        'request': request.dict(),
        'created_at': datetime.now().isoformat(),
        'position': task_queue.qsize() + 1
    }

    # 加入队列
    await task_queue.put(task_id)

    return TaskResponse(
        task_id=task_id,
        status='queued',
        message=f'任务已创建，当前排队位置: {tasks[task_id]["position"]}'
    )


@app.get("/api/task/{task_id}")
async def get_task_status(task_id: str):
    """查询任务状态"""

    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")

    task = tasks[task_id]

    # 计算排队位置
    if task['status'] == 'queued':
        position = 0
        for t_id, t in tasks.items():
            if t['status'] == 'queued' and t['created_at'] < task['created_at']:
                position += 1
        task['position'] = position + 1

    return task


@app.delete("/api/task/{task_id}")
async def cancel_task(task_id: str):
    """取消任务"""

    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")

    task = tasks[task_id]

    if task['status'] in ['completed', 'failed']:
        raise HTTPException(status_code=400, detail="任务已完成，无法取消")

    if task['status'] == 'processing':
        raise HTTPException(status_code=400, detail="任务正在处理中，无法取消")

    # 从队列中移除（标记为取消）
    task['status'] = 'cancelled'
    task['completed_at'] = datetime.now().isoformat()

    return {"message": "任务已取消", "task_id": task_id}


@app.get("/api/tasks")
async def list_tasks():
    """列出所有任务"""
    return {
        "total": len(tasks),
        "queued": sum(1 for t in tasks.values() if t['status'] == 'queued'),
        "processing": sum(1 for t in tasks.values() if t['status'] == 'processing'),
        "completed": sum(1 for t in tasks.values() if t['status'] == 'completed'),
        "failed": sum(1 for t in tasks.values() if t['status'] == 'failed'),
        "tasks": list(tasks.values())
    }


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "Ollama FastAPI Proxy - Task Queue Mode",
        "endpoints": {
            "POST /api/chat/async": "创建异步对话任务",
            "GET /api/task/{task_id}": "查询任务状态",
            "DELETE /api/task/{task_id}": "取消任务",
            "GET /api/tasks": "列出所有任务"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)  # 使用不同端口避免冲突

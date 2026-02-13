# Ollama FastAPI 代理服务

这是一个基于 FastAPI 的 Ollama 代理服务，允许其他机器通过 HTTP API 调用本地的 Ollama 服务。

## 功能特性

- ✅ RESTful API 接口
- ✅ 支持多轮对话
- ✅ 支持文本生成
- ✅ 模型列表查询
- ✅ 模型拉取功能
- ✅ 跨域支持（CORS）
- ✅ 自动 API 文档
- ✅ 支持局域网/公网访问

## 项目结构

```
ollama_FastAPI/
├── main.py              # FastAPI 主应用
├── requirements.txt     # Python 依赖
├── test_client.py       # 测试客户端示例
└── README.md           # 本文档
```

## 环境要求

- Python 3.8+
- Ollama 已安装并运行在本地（默认端口 11434）

## 安装步骤

### 1. 克隆或下载项目

```bash
cd c:\zqn\2026\ollama_FastAPI
```

### 2. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 3. 确认 Ollama 运行

确保 Ollama 已在本地运行：
```bash
ollama list
```

## 启动服务

### 方式一：直接运行

```bash
python main.py
```

### 方式二：使用 uvicorn

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后，将监听在 `0.0.0.0:8000`，其他机器可通过服务器 IP 地址访问。

## API 文档

启动服务后，访问以下地址查看自动生成的 API 文档：

- Swagger UI: `http://你的IP:8000/docs`
- ReDoc: `http://你的IP:8000/redoc`

## API 接口说明

### 1. 获取 API 信息

```http
GET /
```

**响应示例：**
```json
{
  "message": "Ollama FastAPI Proxy",
  "endpoints": {
    "/api/generate": "生成文本",
    "/api/chat": "对话接口",
    "/api/tags": "获取可用模型列表",
    "/api/pull": "拉取模型"
  }
}
```

### 2. 获取模型列表

```http
GET /api/tags
```

**响应示例：**
```json
{
  "models": [
    {
      "name": "llama2:latest",
      "modified_at": "2024-01-01T00:00:00Z",
      "size": 3826793677
    }
  ]
}
```

### 3. 生成文本

```http
POST /api/generate
```

**请求体：**
```json
{
  "model": "llama2",
  "prompt": "你好，请介绍一下自己",
  "stream": false,
  "temperature": 0.7
}
```

**响应示例：**
```json
{
  "model": "llama2",
  "response": "你好！我是一个 AI 助手...",
  "done": true
}
```

### 4. 对话接口

```http
POST /api/chat
```

**请求体：**
```json
{
  "model": "llama2",
  "messages": [
    {"role": "user", "content": "你好"},
    {"role": "assistant", "content": "你好！有什么可以帮助你的吗？"},
    {"role": "user", "content": "介绍一下 Python"}
  ],
  "stream": false,
  "temperature": 0.7
}
```

**响应示例：**
```json
{
  "model": "llama2",
  "message": {
    "role": "assistant",
    "content": "Python 是一种高级编程语言..."
  },
  "done": true
}
```

### 5. 拉取模型

```http
POST /api/pull?model=llama2
```

## 使用示例

### Python 客户端

```python
import requests

# 服务器地址
BASE_URL = "http://服务器IP:8000"

# 获取模型列表
response = requests.get(f"{BASE_URL}/api/tags")
print(response.json())

# 对话
chat_data = {
    "model": "llama2",
    "messages": [
        {"role": "user", "content": "你好"}
    ],
    "stream": False
}
response = requests.post(f"{BASE_URL}/api/chat", json=chat_data)
print(response.json())
```

### JavaScript 客户端

```javascript
// 获取模型列表
fetch('http://服务器IP:8000/api/tags')
  .then(res => res.json())
  .then(data => console.log(data));

// 对话
fetch('http://服务器IP:8000/api/chat', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    model: 'llama2',
    messages: [
      {role: 'user', content: '你好'}
    ],
    stream: false
  })
})
  .then(res => res.json())
  .then(data => console.log(data));
```

### cURL

```bash
# 获取模型列表
curl http://服务器IP:8000/api/tags

# 生成文本
curl -X POST http://服务器IP:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama2",
    "prompt": "你好",
    "stream": false
  }'
```

## 测试

运行提供的测试客户端：

```bash
# 修改 test_client.py 中的 BASE_URL
python test_client.py
```

## 配置说明

### 修改 Ollama 地址

如果 Ollama 不在默认端口，修改 [main.py](main.py) 中的配置：

```python
OLLAMA_BASE_URL = "http://localhost:11434"  # 修改为实际地址
```

### 修改服务端口

```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)  # 修改 port
```

### 超时设置

默认超时时间：
- 普通请求：300 秒（5 分钟）
- 拉取模型：600 秒（10 分钟）

可在 [main.py](main.py) 中的 `httpx.AsyncClient(timeout=300.0)` 调整。

## 安全注意事项

1. **防火墙设置**：确保端口 8000 已开放
2. **生产环境**：建议使用反向代理（Nginx/Apache）
3. **身份验证**：生产环境建议添加 API Key 验证
4. **HTTPS**：生产环境建议启用 SSL/TLS

### 添加 API Key 验证示例

```python
from fastapi import Header, HTTPException

API_KEY = "your-secret-key"

async def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

# 在路由中使用
@app.post("/api/chat", dependencies=[Depends(verify_api_key)])
async def chat(request: ChatRequest):
    ...
```

## 常见问题

### 1. 其他机器无法访问

- 检查防火墙是否开放 8000 端口
- 确认服务器 IP 地址正确
- 确认使用 `0.0.0.0` 而不是 `127.0.0.1`

### 2. 连接超时

- 检查 Ollama 是否正常运行
- 增加 `httpx.AsyncClient` 的超时时间

### 3. 模型未找到

- 使用 `ollama list` 查看已安装的模型
- 使用 `/api/pull` 端点拉取需要的模型

## 许可证

MIT License

## 作者

Created by qin - 2026

## 更新日志

### v1.0.0 (2026-02-09)
- 初始版本
- 支持基本的 generate 和 chat 接口
- 支持模型列表查询和拉取
- 添加 CORS 支持
----------------------------------------------
----------------------------------------
測試：
1.
curl http://localhost:8000/
{"message":"Ollama FastAPI Proxy","endpoints":{"/api/generate":"生成文本","/api/chat":"对话接口","/api/tags":"获取可用模型列表","/api/pull":"拉取模型"}}
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed

  0     0    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
100   172  100   172    0     0    786      0 --:--:-- --:--:-- --:--:--   788

2.curl http://localhost:8000/api/tags
{"models":[{"name":"deepseek-r1:14b","model":"deepseek-r1:14b","modified_at":"2025-11-19T22:03:32.6683156-05:00","size":8988112209,"digest":"c333b7232bdb521236694ffbb5f5a6b11cc45d98e9142c73123b670fca400b09","details":{"parent_model":"","format":"gguf","family":"qwen2","families":["qwen2"],"parameter_size":"14.8B","quantization_level":"Q4_K_M"}}]}
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed

  0     0    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
100   348  100   348    0     0    477      0 --:--:-- --:--:-- --:--:--   478

3.完美！发现你有 deepseek-r1:14b 模型。现在测试对话接口：

curl -X POST http://localhost:8000/api/chat -H "Content-Type: application/json" -d "{\"model\":\"deepseek-r1:14b\",\"messages\":[{\"role\":\"user\",\"content\":\"你好，用一句话介绍你自己\"}],\"stream\":false}"

{"model":"deepseek-r1:14b","created_at":"2026-02-09T14:37:02.7317983Z","message":{"role":"assistant","content":"It seems like your message might be incomplete or unclear. Could you please provide more details or clarify what you're asking about? I'm here to help! 😊"},"done":true,"done_reason":"stop","total_duration":13050387400,"load_duration":10796793200,"prompt_eval_count":8,"prompt_eval_duration":135311500,"eval_count":38,"eval_duration":1901027300}
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed

  0     0    0     0    0     0      0      0 --:--:-- --:--:-- --:--:--     0
100    96    0     0  100    96      0     78  0:00:01  0:00:01 --:--:--    78
100    96    0     0  100    96      0     43  0:00:02  0:00:02 --:--:--    43
100    96    0     0  100    96      0     29  0:00:03  0:00:03 --:--:--    29
100    96    0     0  100    96      0     22  0:00:04  0:00:04 --:--:--    22
100    96    0     0  100    96      0     18  0:00:05  0:00:05 --:--:--    18
100    96    0     0  100    96      0     15  0:00:06  0:00:06 --:--:--     0
100    96    0     0  100    96      0     13  0:00:07  0:00:07 --:--:--     0
100    96    0     0  100    96      0     11  0:00:08  0:00:08 --:--:--     0
100    96    0     0  100    96      0     10  0:00:09  0:00:09 --:--:--     0
100    96    0     0  100    96      0      9  0:00:10  0:00:10 --:--:--     0
100    96    0     0  100    96      0      8  0:00:12  0:00:11  0:00:01     0
100    96    0     0  100    96      0      7  0:00:13  0:00:12  0:00:01     0
100    96    0     0  100    96      0      7  0:00:13  0:00:13 --:--:--     0
 17   555    0     0  100    96      0      6  0:00:16  0:00:13  0:00:03     0
100   555  100   459  100    96     33      6  0:00:16  0:00:13  0:00:03   132

--------------------------------------
------------------------------------
现在可以：
从其他机器访问你的 API：


# 获取你的 IP 地址
ipconfig
然后在其他机器上使用：


import requests

# 替换为你的服务器 IP
response = requests.post("http://你的IP:8000/api/chat", json={
    "model": "deepseek-r1:14b",
    "messages": [{"role": "user", "content": "Hello"}],
    "stream": False
})
print(response.json())
或者使用 curl：


curl -X POST http://你的IP:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"model":"deepseek-r1:14b","messages":[{"role":"user","content":"Hello"}],"stream":false}'
需要我帮你获取本机 IP 地址吗？


-----------------------
看起来你的系统还没有安装 Node.js（PM2 需要 Node.js 环境）。

你有两个选择：
选项 A：安装 Node.js + PM2（需要几分钟）
下载 Node.js：https://nodejs.org/（选择 LTS 版本）
安装完成后，再运行：

npm install -g pm2
pm2 start ecosystem.config.js
选项 B：改用更简单的方案（推荐）
使用 Windows 批处理脚本 + 任务计划程序，不需要安装额外软件。

我可以帮你创建：

启动脚本（双击就能运行）
开机自启动配置
后台运行（不显示窗口）

------解决方案：
✅ 方案 1：保持模型"热"（最简单）
让 Ollama 一直把模型留在内存中：


# 设置 Ollama 环境变量
set OLLAMA_KEEP_ALIVE=-1
这样第二次请求就只需要 2 秒了！

-----deepseek 14b 时间分解：
字段	纳秒值	转换为秒	说明
total_duration	13,050,387,400	13.05 秒	总耗时
load_duration	10,796,793,200	10.8 秒	加载模型
prompt_eval_duration	135,311,500	0.14 秒	处理提示词
eval_duration	1,901,027,300	1.9 秒	生成回答

curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"deepseek-r1:8b\",\"messages\":[{\"role\":\"user\",\"content\":\"你好，用一句话介绍你自己\"}],\"stream\":false}"
测试步骤：
1️⃣ 重启 FastAPI 服务

# 停止当前服务（Ctrl+C）
# 重新启动
python main.py
2️⃣ 运行队列测试

python test_queue.py
3️⃣ 或手动查询队列状态

curl http://localhost:8000/api/queue/status
如果要重置并查看当前状态：
python reset_queue.py

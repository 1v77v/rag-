# 企业知识库智能问答系统

基于 **FastAPI + LangChain + Chroma + Streamlit** 构建的企业知识库 RAG 问答系统。系统支持上传企业文档，自动解析、分块、向量化并写入本地向量库，用户可以通过前端页面进行带引用来源的智能问答。

本项目适合作为企业内部知识库问答、文档检索增强问答、RAG Demo 或课程/毕设项目基础版本。

## 功能特性

- **多格式文档上传**：支持 `PDF`、`DOCX`、`DOC`、`TXT`、`MD`
- **扫描版 PDF OCR**：文本不足时可自动尝试 OCR 识别
- **文档自动分块**：基于 LangChain 文本切分器进行分块
- **本地向量检索**：使用 Chroma 作为持久化向量数据库
- **本地 Embedding 模型**：默认使用 `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- **DeepSeek / OpenAI 兼容接口**：通过 LangChain OpenAI 兼容接口调用聊天模型
- **流式问答输出**：支持 SSE 流式返回回答内容
- **引用来源展示**：回答时展示文档来源、页码、分块 ID
- **会话记忆**：基于 `session_id` 保存多轮对话上下文
- **深色前端 UI**：Streamlit 深色主题、聊天气泡、毛玻璃侧边栏、文件拖拽上传区域
- **Docker 支持**：提供 `Dockerfile` 和 `docker-compose.yml`

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 前端 | Streamlit |
| 后端 | FastAPI / Uvicorn |
| RAG 编排 | LangChain |
| 向量数据库 | ChromaDB |
| Embedding | HuggingFace SentenceTransformers |
| 大模型接口 | DeepSeek API / OpenAI Compatible API |
| 文档解析 | PyPDF / docx2txt / unstructured |
| OCR | pypdfium2 / rapidocr-onnxruntime |

## 项目结构

```text
.
├── backend/
│   ├── app/
│   │   ├── config.py          # 环境变量配置
│   │   ├── main.py            # FastAPI 接口入口
│   │   ├── models.py          # Pydantic 请求/响应模型
│   │   ├── rag.py             # 文档解析、向量化、检索、问答逻辑
│   │   └── session_store.py   # 简单会话记忆
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app.py                 # Streamlit 前端页面
│   ├── Dockerfile
│   └── requirements.txt
├── .env.example               # 环境变量示例
├── docker-compose.yml
├── start.ps1                  # Docker 启动脚本
└── README.md
```

## 环境要求

- Python 3.11 或 3.12
- Windows / macOS / Linux 均可
- 如使用 Docker：Docker Desktop + Docker Compose
- DeepSeek API Key 或 OpenAI API Key

## 本地运行方式

以下以 Windows PowerShell 为例，项目目录假设为：

```text
D:\cursor-work
```

### 1. 创建并激活虚拟环境

如果项目中已经有 `.venv`，可以跳过创建步骤，直接激活。

```powershell
cd D:\cursor-work
python -m venv .venv
.\.venv\Scripts\activate
```

### 2. 安装依赖

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m pip install -r frontend\requirements.txt
```

### 3. 配置 DeepSeek API Key

在 `backend` 目录下新建 `.env` 文件：

```text
D:\cursor-work\backend\.env
```

DeepSeek Chat 推荐配置：

```env
CHAT_API_KEY=你的DeepSeek_API_Key
CHAT_BASE_URL=https://api.deepseek.com
CHAT_MODEL=deepseek-chat
EMBEDDING_PROVIDER=local
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
CHROMA_PERSIST_DIR=./data/chroma
CHROMA_COLLECTION=enterprise_kb
CHUNK_SIZE=1200
CHUNK_OVERLAP=200
MAX_CONTEXT_CHUNKS=6
ALLOWED_ORIGINS=*
OCR_ENABLED=true
OCR_MIN_TEXT_CHARS=80
OCR_RENDER_SCALE=2.0
```

如需使用 DeepSeek R1，可改为：

```env
CHAT_MODEL=deepseek-reasoner
```

> 注意：`.env` 中不要加引号，不要在等号两边加空格。不要把真实密钥提交到 GitHub。

### 4. 启动后端

打开一个 PowerShell 终端：

```powershell
cd D:\cursor-work\backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

看到以下信息说明后端启动成功：

```text
Uvicorn running on http://127.0.0.1:8000
```

后端接口文档：

```text
http://127.0.0.1:8000/docs
```

### 5. 启动前端

再打开一个新的 PowerShell 终端：

```powershell
cd D:\cursor-work
.\.venv\Scripts\python.exe -m streamlit run frontend\app.py --server.port 8501 --server.address 127.0.0.1
```

前端访问地址：

```text
http://127.0.0.1:8501
```

如果 Streamlit 第一次启动要求输入邮箱，直接按回车跳过即可。

## Docker 运行方式

### 1. 复制环境变量文件

```bash
cp .env.example .env
```

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

然后编辑根目录 `.env`，填入你的 DeepSeek 或 OpenAI 配置。

### 2. 启动服务

```bash
docker compose up --build
```

访问：

- 前端页面：`http://localhost:8501`
- 后端 API：`http://localhost:8000`
- API 文档：`http://localhost:8000/docs`

## 使用说明

1. 打开前端页面：`http://127.0.0.1:8501`
2. 在侧边栏确认后端接口地址为：`http://localhost:8000` 或 `http://127.0.0.1:8000`
3. 进入“文档入库”页签
4. 上传文档并点击“开始解析并建立索引”
5. 等待提示“索引构建完成”
6. 切换到“智能问答”页签
7. 输入问题并点击“开始提问”
8. 查看 AI 回答和引用来源

## API 简介

### 健康检查

```http
GET /health
```

### 上传文档并建立索引

```http
POST /upload
Content-Type: multipart/form-data
```

请求字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| files | file[] | 上传的文档文件，支持多文件 |

### 非流式问答

```http
POST /chat
Content-Type: application/json
```

请求示例：

```json
{
  "question": "二季度预测中，智能中控屏环比增长预计多少？",
  "session_id": "demo-session",
  "top_k": 6
}
```

### 流式问答

```http
POST /chat/stream
Content-Type: application/json
Accept: text/event-stream
```

返回事件：

| event | 说明 |
| --- | --- |
| sources | 引用来源 |
| token | 回答片段 |
| done | 回答完成 |
| error | 生成失败信息 |

## 环境变量说明

| 变量名 | 默认值 | 说明 |
| --- | --- | --- |
| `OPENAI_API_KEY` | 空 | OpenAI 官方 API Key |
| `CHAT_API_KEY` | 空 | DeepSeek 或其他 OpenAI 兼容接口 API Key |
| `CHAT_BASE_URL` | 空 | 聊天模型接口地址，如 `https://api.deepseek.com` |
| `CHAT_MODEL` | `gpt-4o-mini` | 聊天模型名称 |
| `EMBEDDING_PROVIDER` | `local` | Embedding 提供方，默认本地 |
| `EMBEDDING_MODEL` | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 本地向量模型 |
| `EMBEDDING_LOCAL_FILES_ONLY` | `true` | 是否优先使用本地 HuggingFace 缓存 |
| `CHROMA_PERSIST_DIR` | `./data/chroma` | Chroma 持久化目录 |
| `CHROMA_COLLECTION` | `enterprise_kb` | Chroma collection 名称 |
| `CHUNK_SIZE` | `1200` | 文档分块大小 |
| `CHUNK_OVERLAP` | `200` | 分块重叠长度 |
| `MAX_CONTEXT_CHUNKS` | `6` | 最大检索上下文数量 |
| `OCR_ENABLED` | `true` | 是否启用 PDF OCR |
| `OCR_MIN_TEXT_CHARS` | `80` | PDF 文本少于该值时触发 OCR |
| `OCR_RENDER_SCALE` | `2.0` | OCR 渲染缩放倍数 |

## 常见问题

### 1. 上传文档一直显示“系统正在解析文档并写入向量库”

可能原因：

- 首次加载本地 Embedding 模型较慢
- 上传的是扫描版 PDF，触发 OCR，耗时较长
- HuggingFace 模型未下载且网络不可用

本项目已默认优先使用本地 HuggingFace 缓存。如果本地没有模型，需要联网运行一次完成下载，或将 `EMBEDDING_MODEL` 改成本地模型路径。

### 2. 只有引用来源，没有 AI 回答

说明向量检索成功，但聊天模型调用失败。请检查：

- `backend/.env` 是否存在
- `CHAT_API_KEY` 是否填写正确
- `CHAT_BASE_URL` 是否正确
- `CHAT_MODEL` 是否为 DeepSeek 支持的模型名
- 修改 `.env` 后是否重启后端

DeepSeek 推荐：

```env
CHAT_API_KEY=你的DeepSeek_API_Key
CHAT_BASE_URL=https://api.deepseek.com
CHAT_MODEL=deepseek-chat
```

### 3. `ChunkedEncodingError: Response ended prematurely`

表示流式回答过程中后端连接提前中断，通常是大模型接口报错、API Key 未配置、网络异常或服务端进程退出。查看后端终端日志可定位具体原因。

### 4. Streamlit 第一次运行要求输入邮箱

这是 Streamlit 的欢迎提示，直接按回车跳过即可。

### 5. 不要提交哪些文件到 GitHub？

不要提交：

- `.env`
- `backend/.env`
- `.venv/`
- `backend/data/`
- `data/`
- `*.log`
- `.idea/`

项目已提供 `.gitignore` 进行忽略。

## 开发说明

### 后端主要逻辑

- `backend/app/main.py`：定义 FastAPI 接口
- `backend/app/rag.py`：负责文档加载、OCR、分块、向量化、检索和回答生成
- `backend/app/config.py`：读取 `.env` 环境变量
- `backend/app/session_store.py`：维护简单会话上下文

### 前端主要逻辑

- `frontend/app.py`：Streamlit 页面、上传文档、流式问答展示、引用来源展示、深色 UI 样式

## 后续可优化方向

- 增加用户登录和权限控制
- 增加异步任务队列，避免大文件上传阻塞请求
- 增加 rerank 模型提升检索质量
- 使用 Redis / 数据库持久化会话历史
- 增加文档管理、删除、重建索引功能
- 增加接口日志、监控、错误追踪
- 支持更多模型供应商
- 支持知识库多租户隔离

## License

本项目仅用于学习、演示和二次开发参考。实际生产使用请根据业务需求补充安全、权限、审计和数据合规能力。

# Life Tutor — 全本地 AI 生活导师

## 前置准备（首次使用，5 分钟）

### 1. 安装 Docker Desktop
- 下载: https://www.docker.com/products/docker-desktop/
- 安装后启动 Docker Desktop

### 2. 安装 Ollama（本地 LLM）
- 下载: https://ollama.com
- 安装后拉取模型:
```bash
ollama pull qwen3:8b          # 对话模型 (~5GB)
ollama pull nomic-embed-text  # Embedding 模型 (~274MB)
```

## 启动

```bash
./start.sh
```

或手动三步:
```bash
# 1. 数据库
docker compose up -d

# 2. 后端 (port 8000)
cd backend && uvicorn app.main:app --reload --port 8000

# 3. 前端 (port 3000)
cd frontend && npm run dev
```

访问 http://localhost:3000

## 技术栈

- 前端: Next.js + TypeScript + Tailwind CSS + shadcn/ui
- 后端: Python FastAPI + SQLAlchemy async + pgvector
- 数据库: PostgreSQL 16 + pgvector
- AI: Ollama (qwen3:8b + nomic-embed-text) — 完全本地，无需 API Key

## 切换回 OpenAI

编辑 `backend/.env`:
```
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=sk-your-key
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIM=1536
CHAT_MODEL=gpt-4o-mini
```

#!/bin/bash
# Life Tutor — 一键启动脚本（SQLite 版，无需 Docker）
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON="/Users/wsh/.workbuddy/binaries/python/envs/lifetutor/bin/python3"

echo "=== Life Tutor ==="

# 1. 检查 .env
echo "[1/3] 检查配置..."
if [ ! -f "$PROJECT_DIR/backend/.env" ]; then
    echo "  backend/.env 不存在，从 .env.example 创建..."
    cp "$PROJECT_DIR/backend/.env.example" "$PROJECT_DIR/backend/.env"
    echo "  !!! 请编辑 backend/.env，填入你的 OPENAI_API_KEY !!!"
    echo ""
    echo "  获取 API Key: https://platform.openai.com/api-keys"
    echo "  编辑后重新运行: ./start.sh"
    exit 1
fi

# 检查 API key 是否已配置
if grep -q "sk-your-key-here" "$PROJECT_DIR/backend/.env" 2>/dev/null; then
    echo "  !!! 你还没有配置 OPENAI_API_KEY !!!"
    echo ""
    echo "  1. 去 https://platform.openai.com/api-keys 创建 API Key"
    echo "  2. 编辑 backend/.env，替换 OPENAI_API_KEY=sk-your-key-here"
    echo "  3. 重新运行: ./start.sh"
    exit 1
fi

echo "  配置已就绪"

# 2. 初始化数据库
echo "[2/3] 初始化数据库 (SQLite)..."
cd "$PROJECT_DIR/backend"
"$PYTHON" -c "
import asyncio
from app.core.database import init_db
asyncio.run(init_db())
print('  Database ready')
"

# 3. 启动后端 + 前端
echo "[3/3] 启动服务..."
"$PYTHON" -m uvicorn app.main:app --reload --port 8000 --log-level warning &
BACKEND_PID=$!

cd "$PROJECT_DIR/frontend"
NODE_OPTIONS="" npm run dev -- -p 3000 &
FRONTEND_PID=$!

echo ""
echo "=== 启动完成 ==="
echo "前端: http://localhost:3000"
echo "后端: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM
wait

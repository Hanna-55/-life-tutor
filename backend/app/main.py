from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import chat, conversations, events, insights, memories
from app.core.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Life Tutor API",
    description="Personal AI life companion",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow all origins in deployment, localhost in dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(events.router)
app.include_router(memories.router)
app.include_router(chat.router)
app.include_router(conversations.router)
app.include_router(insights.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "life-tutor"}


# Serve static frontend (must be last to not override API routes)
import os
static_dir = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

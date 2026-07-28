from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import chat

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat_endpoint(
    data: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """Send a message to Life Tutor for personalized response."""
    return await chat(db, data.message)

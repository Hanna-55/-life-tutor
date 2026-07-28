from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.memory import LongTermMemory, ShortTermItem
from app.schemas.memory import (
    LongTermMemoryResponse,
    ShortTermItemCreate,
    ShortTermItemResponse,
)
from app.services.embedding_service import embed_text

router = APIRouter(prefix="/api/memories", tags=["memories"])


@router.post("/short-term", response_model=ShortTermItemResponse, status_code=201)
async def create_short_term_item(
    data: ShortTermItemCreate,
    db: AsyncSession = Depends(get_db),
):
    """Add a short-term item (today's goal, activity, or thought)."""
    from datetime import datetime, timedelta

    item = ShortTermItem(
        type=data.type,
        content=data.content,
        related_event_id=data.related_event_id,
        expires_at=datetime.utcnow() + timedelta(hours=24),
    )

    # Generate embedding
    try:
        item.embedding = await embed_text(data.content)
    except Exception:
        pass

    db.add(item)
    await db.commit()
    await db.refresh(item)
    return ShortTermItemResponse.model_validate(item)


@router.get("/short-term", response_model=list[ShortTermItemResponse])
async def list_short_term_items(
    db: AsyncSession = Depends(get_db),
):
    """Get today's active short-term items."""
    from sqlalchemy import text

    result = await db.execute(
        text("""
            SELECT id FROM short_term_items
            WHERE user_id = 'default'
              AND expires_at > datetime('now')
            ORDER BY created_at DESC
        """)
    )
    rows = result.fetchall()
    items = []
    for row in rows:
        item = await db.get(ShortTermItem, row.id)
        if item:
            items.append(item)

    return [ShortTermItemResponse.model_validate(i) for i in items]


@router.get("/long-term", response_model=list[LongTermMemoryResponse])
async def list_long_term_memories(
    category: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """List long-term memories, optionally filtered by category."""
    query = select(LongTermMemory).order_by(LongTermMemory.confidence.desc())

    if category:
        query = query.where(LongTermMemory.category == category)

    query = query.limit(limit)
    result = await db.execute(query)
    memories = result.scalars().all()
    return [LongTermMemoryResponse.model_validate(m) for m in memories]

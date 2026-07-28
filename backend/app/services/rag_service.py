"""RAG service — retrieve relevant context and build prompts."""

import math

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.event import Event
from app.models.memory import LongTermMemory, ShortTermItem


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


async def search_events(
    db: AsyncSession,
    query_embedding: list[float],
    top_k: int = 10,
) -> list[Event]:
    """Search events by vector similarity."""
    result = await db.execute(
        select(Event).where(Event._embedding.isnot(None)).limit(500)
    )
    events = result.scalars().all()

    scored = []
    for e in events:
        emb = e.embedding
        if emb and len(emb) == len(query_embedding):
            scored.append((cosine_similarity(query_embedding, emb), e))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [s[1] for s in scored[:top_k]]


async def search_memories(
    db: AsyncSession,
    query_embedding: list[float],
    top_k: int = 10,
) -> list[LongTermMemory]:
    """Search long-term memories by vector similarity."""
    result = await db.execute(
        select(LongTermMemory)
        .where(LongTermMemory._embedding.isnot(None))
        .limit(500)
    )
    memories = result.scalars().all()

    scored = []
    for m in memories:
        emb = m.embedding
        if emb and len(emb) == len(query_embedding):
            scored.append((cosine_similarity(query_embedding, emb), m))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [s[1] for s in scored[:top_k]]


async def search_short_term(
    db: AsyncSession,
    query_embedding: list[float],
    top_k: int = 5,
) -> list[ShortTermItem]:
    """Search short-term items by vector similarity."""
    from datetime import datetime

    now = datetime.utcnow().isoformat()
    result = await db.execute(
        select(ShortTermItem)
        .where(ShortTermItem._embedding.isnot(None))
        .where(ShortTermItem.expires_at > now)
        .limit(200)
    )
    items = result.scalars().all()

    scored = []
    for item in items:
        emb = item.embedding
        if emb and len(emb) == len(query_embedding):
            scored.append((cosine_similarity(query_embedding, emb), item))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [s[1] for s in scored[:top_k]]


def build_context(
    events: list[Event],
    memories: list[LongTermMemory],
    short_term: list[ShortTermItem],
) -> str:
    """Build a context string for the LLM prompt."""
    parts = []

    if memories:
        parts.append("## hanna 的长期记忆")
        for m in memories:
            label = {
                "value": "价值观",
                "career_preference": "职业偏好",
                "behavior_pattern": "行为模式",
                "skill": "技能",
                "interest": "兴趣",
                "lesson": "教训",
            }.get(m.category, m.category)
            parts.append(
                f"- [{label}] {m.content} "
                f"(置信度={m.confidence:.0%}, 证据={m.evidence_type})"
            )

    if events:
        parts.append("\n## 相关事件")
        for e in events:
            line = f"- [{e.event_date}] [{e.type}] {e.title}"
            if e.outcome:
                line += f" → {e.outcome}"
            if e.lessons_learned:
                line += f" | 教训: {e.lessons_learned}"
            parts.append(line)

    if short_term:
        parts.append("\n## 今日上下文")
        for s in short_term:
            parts.append(f"- [{s.type}] {s.content}")

    return "\n".join(parts)

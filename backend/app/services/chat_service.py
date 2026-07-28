"""Chat service: orchestrates RAG retrieval + LLM response."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.llm import chat_completion
from app.services.embedding_service import embed_text
from app.schemas.chat import ChatResponse
from app.services.rag_service import (
    build_context,
    search_events,
    search_memories,
    search_short_term,
)

CHAT_SYSTEM_PROMPT = """你是 Life Tutor，一个深入了解 hanna 个人历史的 AI 伴侣。

## 你的原则
1. 你基于 hanna 的个人历史来推理，绝不给出泛泛的通用建议
2. 如果检索到的信息不足以个性化回答，坦诚说明，不要编造
3. 使用数据中的具体例子来支持你的观点
4. 语气温暖但直接，不要使用"亲爱的"、"您"等客套称呼

## hanna 的个人背景
{context}

请基于以上信息回答 hanna 的问题。"""


async def chat(db: AsyncSession, message: str) -> ChatResponse:
    # Generate query embedding
    query_emb = await embed_text(message)

    # Retrieve from all three sources
    events = await search_events(db, query_emb, top_k=10)
    memories = await search_memories(db, query_emb, top_k=10)
    short_term = await search_short_term(db, query_emb, top_k=5)

    # Build context
    context = build_context(events, memories, short_term)

    # If nothing found, adjust prompt
    if not context.strip():
        system_prompt = CHAT_SYSTEM_PROMPT.format(
            context="（暂无足够的个人数据。请诚实告诉用户需要先记录一些生活事件。）"
        )
    else:
        system_prompt = CHAT_SYSTEM_PROMPT.format(context=context)

    # Generate response
    reply = await chat_completion(
        system_prompt=system_prompt,
        user_message=message,
        temperature=0.7,
        max_tokens=1500,
    )

    # Collect sources for transparency
    sources = []
    for m in memories[:3]:
        sources.append(f"[长期记忆] {m.content}")
    for e in events[:3]:
        sources.append(f"[事件] {e.title}")

    return ChatResponse(reply=reply, sources=sources)

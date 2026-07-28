"""Extract long-term memories from life events using LLM."""

import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.llm import chat_completion
from app.services.embedding_service import embed_text
from app.models.event import Event
from app.models.memory import LongTermMemory

MEMORY_EXTRACTION_PROMPT = """你是一个记忆提取系统。分析以下生活事件，提取可长期保存的个人信息。

## 提取规则
1. **价值观(value)**: 用户明确表达或强烈暗示的价值观、信念、原则 → evidence_type=explicit
2. **职业偏好(career_preference)**: 用户在工作/研究中喜欢或排斥的环境、角色、任务类型 → evidence_type=inferred
3. **行为模式(behavior_pattern)**: 用户反复表现出的行为倾向、工作习惯 → evidence_type=inferred
4. **技能(skill)**: 用户掌握或正在发展的能力 → evidence_type=explicit
5. **兴趣(interest)**: 用户持续关注或投入的领域 → evidence_type=inferred
6. **教训(lesson)**: 用户从经历中学到的可迁移经验 → evidence_type=explicit

## 输出格式
每行一条记忆，JSON 格式：
{{"category": "value", "evidence_type": "explicit", "content": "一句话陈述", "confidence": 0.8}}

## 重要约束
- 只提取经得起时间考验的信息，忽略一次性细节
- 每条记忆用一句话表达，不要超过30个字
- confidence 取值 0.3-1.0，基于证据明确程度
- 如果事件中没有值得长期保存的信息，返回空数组 []
- 只输出 JSON 数组，不要解释

## 事件
{event_text}

## 已有长期记忆（用于去重参考）
{existing_memories}

请提取值得长期保存的记忆："""


async def build_existing_memories_context(db: AsyncSession) -> str:
    result = await db.execute(
        select(LongTermMemory).order_by(LongTermMemory.confidence.desc()).limit(30)
    )
    memories = result.scalars().all()
    if not memories:
        return "暂无已有记忆"

    lines = []
    for m in memories:
        lines.append(f"- [{m.category}] {m.content} (confidence={m.confidence})")
    return "\n".join(lines)


async def extract_memories_from_event(
    db: AsyncSession, event: Event,
) -> list[LongTermMemory]:
    existing_context = await build_existing_memories_context(db)
    event_text = event.to_text()

    try:
        response = await chat_completion(
            system_prompt=MEMORY_EXTRACTION_PROMPT.format(
                event_text=event_text,
                existing_memories=existing_context,
            ),
            user_message="请分析以上事件，提取值得长期保存的记忆。",
            temperature=0.3,
            max_tokens=1000,
        )
        extracted = json.loads(response)
    except (json.JSONDecodeError, Exception):
        return []

    if not isinstance(extracted, list):
        return []

    new_memories = []
    for item in extracted:
        if not isinstance(item, dict):
            continue
        category = item.get("category", "")
        content = item.get("content", "")
        evidence_type = item.get("evidence_type", "inferred")
        confidence = float(item.get("confidence", 0.5))

        if not content or category not in {
            "value", "career_preference", "behavior_pattern",
            "skill", "interest", "lesson",
        }:
            continue

        is_dup = await _check_duplicate(db, content)
        if is_dup:
            continue

        memory = LongTermMemory(
            category=category,
            content=content,
            evidence_type=evidence_type,
            confidence=confidence,
            source_event_ids=[event.id],
        )

        try:
            memory.embedding = await embed_text(content)
        except Exception:
            pass

        db.add(memory)
        new_memories.append(memory)

    if new_memories:
        await db.commit()

    return new_memories


async def _check_duplicate(db: AsyncSession, content: str) -> bool:
    result = await db.execute(
        select(LongTermMemory).where(LongTermMemory.content == content)
    )
    existing = result.scalar_one_or_none()
    return existing is not None

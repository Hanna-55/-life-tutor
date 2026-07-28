"""Generate personal insights from accumulated data."""

from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.llm import chat_completion
from app.models.event import Event
from app.models.insight import Insight
from app.models.memory import LongTermMemory

INSIGHT_PROMPT = """你是 Life Tutor 的洞察引擎。分析用户的长期记忆和近期事件，生成有意义的个人洞察。

## 数据

### 长期记忆（用户的模式、偏好、价值观）
{memories}

### 近期事件（最近 {days} 天）
{events}

## 任务
生成 3-5 条洞察，每条聚焦一个方面：
1. 行为模式：用户的工作/生活模式是否有变化？
2. 兴趣演进：用户的兴趣和关注点有何变化？
3. 技能成长：用户在哪些能力上有提升？
4. 决策质量：用户的决策结果是否符合预期？
5. 潜在风险：基于模式，有什么需要注意的问题？

## 输出格式
每行一条洞察，JSON 格式：
{{"title": "洞察标题", "content": "详细分析", "category": "pattern/interest/skill/decision/risk"}}

只输出 JSON 数组，不要其他内容。"""

SUMMARY_PROMPT = """你是 Life Tutor。生成一份简洁的个人回顾摘要。

## 近期事件（最近 {days} 天）
{events}

## 长期记忆变化
{memories}

请用 3-5 句话总结这段时间的关键变化、成就和需要注意的事项。语气温暖但直接。
不要使用"亲爱的"等称呼，直接说事。"""


async def generate_insights(
    db: AsyncSession,
    days: int = 90,
) -> Insight:
    """Generate an insight report based on recent data."""
    cutoff = date.today() - timedelta(days=days)

    # Fetch memories
    mem_result = await db.execute(
        select(LongTermMemory).order_by(LongTermMemory.confidence.desc())
    )
    memories = mem_result.scalars().all()
    memories_text = "\n".join(
        f"- [{m.category}] {m.content} (置信度={m.confidence:.0%})"
        for m in memories[:50]
    ) or "暂无长期记忆"

    cutoff_str = cutoff.isoformat()

    # Fetch events
    evt_result = await db.execute(
        select(Event)
        .where(Event.event_date >= cutoff_str)
        .order_by(Event.event_date.desc())
        .limit(50)
    )
    events = evt_result.scalars().all()
    events_text = "\n".join(
        f"- [{e.event_date}] [{e.type}] {e.title}"
        + (f" → 结果: {e.outcome}" if e.outcome else "")
        for e in events
    ) or "暂无近期事件"

    # Generate insights
    try:
        response = await chat_completion(
            system_prompt=INSIGHT_PROMPT.format(
                memories=memories_text,
                events=events_text,
                days=days,
            ),
            user_message="请分析以上数据，生成个人洞察。",
            temperature=0.5,
            max_tokens=1500,
        )

        import json
        items = json.loads(response)
        if not isinstance(items, list):
            items = []
    except Exception:
        items = []

    # Build insight content
    content_lines = []
    titles = []
    categories = set()

    for item in items:
        if isinstance(item, dict):
            title = item.get("title", "")
            body = item.get("content", "")
            cat = item.get("category", "")
            if title and body:
                content_lines.append(f"## {title}\n{body}")
                titles.append(title)
                categories.add(cat)

    if not content_lines:
        content_lines.append("暂无足够数据生成洞察。")

    insight = Insight(
        title="; ".join(titles[:3]) if titles else "个人洞察报告",
        content="\n\n".join(content_lines),
        category="; ".join(categories) if categories else None,
        period_start=cutoff_str,
        period_end=date.today().isoformat(),
        source_event_ids=[e.id for e in events[:20]],
        source_memory_ids=[m.id for m in memories[:20]],
    )

    db.add(insight)
    await db.commit()
    await db.refresh(insight)

    return insight


async def generate_summary(
    db: AsyncSession,
    days: int = 7,
) -> str:
    """Generate a brief summary of recent activity."""
    cutoff = date.today() - timedelta(days=days)
    cutoff_str = cutoff.isoformat()

    # Events
    evt_result = await db.execute(
        select(Event)
        .where(Event.event_date >= cutoff_str)
        .order_by(Event.event_date.desc())
    )
    events = evt_result.scalars().all()
    events_text = "\n".join(
        f"- [{e.event_date}] {e.title}" for e in events
    ) or "暂无事件"

    # Memories
    mem_result = await db.execute(
        select(LongTermMemory).order_by(LongTermMemory.confidence.desc()).limit(20)
    )
    memories = mem_result.scalars().all()
    memories_text = "\n".join(
        f"- {m.content}" for m in memories
    ) or "暂无长期记忆"

    try:
        summary = await chat_completion(
            system_prompt=SUMMARY_PROMPT.format(
                events=events_text,
                memories=memories_text,
                days=days,
            ),
            user_message="请生成回顾摘要。",
            temperature=0.5,
            max_tokens=500,
        )
    except Exception:
        summary = "暂时无法生成摘要。"

    return summary

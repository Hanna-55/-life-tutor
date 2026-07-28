"""Analyze decision patterns using accumulated decision history."""

import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.llm import chat_completion
from app.models.event import Event

DECISION_ANALYSIS_PROMPT = """你是 Life Tutor 的决策分析引擎。分析以下决策记录，给出洞察。

## 所有决策记录
{decisions}

## 分析维度
1. **预测准确性**: 用户的预测有多准？哪些领域判断更准确？
2. **常见决策模式**: 用户反复出现的决策风格是什么？（冲动/谨慎/乐观/保守）
3. **重复性错误**: 用户是否在类似场景下犯了同样的错误？
4. **成功策略**: 哪些决策策略带来了好结果？可以总结出什么方法论？

## 输出格式
纯 JSON，不要 markdown 标记：
{{"prediction_accuracy": "分析...", "decision_patterns": "分析...", "recurring_errors": "分析...", "success_strategies": "分析...", "summary": "一句话总结"}}

只输出 JSON 对象。"""


async def analyze_decisions(db: AsyncSession) -> dict:
    """Analyze all decisions and return structured insights."""
    result = await db.execute(
        select(Event).where(Event.type == "decision").order_by(Event.event_date.desc())
    )
    decisions = result.scalars().all()

    if not decisions:
        return {
            "prediction_accuracy": "还没有决策记录。",
            "decision_patterns": "暂无数据。",
            "recurring_errors": "暂无数据。",
            "success_strategies": "暂无数据。",
            "summary": "请先记录一些决策。",
        }

    # Build decision summaries
    lines = []
    for i, d in enumerate(decisions[:30], 1):
        parts = [f"决策{i}: {d.title}"]
        if d.description:
            parts.append(f"  背景: {d.description}")
        if d.motivation:
            parts.append(f"  理由: {d.motivation}")
        if d.prediction:
            parts.append(f"  预测: {d.prediction}")
        if d.risk_assessment:
            parts.append(f"  风险: {d.risk_assessment}")
        if d.actual_result:
            parts.append(f"  实际结果: {d.actual_result}")
        if d.prediction_accuracy is not None:
            parts.append(f"  准确率: {d.prediction_accuracy:.0%}")
        if d.lessons_learned:
            parts.append(f"  教训: {d.lessons_learned}")
        lines.append("\n".join(parts))

    decisions_text = "\n\n---\n\n".join(lines)

    try:
        response = await chat_completion(
            system_prompt=DECISION_ANALYSIS_PROMPT.format(decisions=decisions_text),
            user_message="请分析这些决策记录。",
            temperature=0.3,
            max_tokens=1500,
        )
        # Strip potential markdown code blocks
        response = response.strip()
        if response.startswith("```"):
            response = response.split("\n", 1)[1]
            if response.endswith("```"):
                response = response[:-3]
        result = json.loads(response)
        if isinstance(result, dict):
            return result
    except Exception:
        pass

    return {
        "prediction_accuracy": "分析生成失败，请重试。",
        "decision_patterns": "",
        "recurring_errors": "",
        "success_strategies": "",
        "summary": "",
    }

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.insight import Insight
from app.schemas.insight import InsightResponse, InsightSummaryResponse
from app.services.insight_generator import generate_insights, generate_summary

router = APIRouter(prefix="/api/insights", tags=["insights"])


@router.post("/generate", response_model=InsightResponse, status_code=201)
async def generate_insight_endpoint(
    days: int = Query(90, ge=7, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Generate a new insight report."""
    insight = await generate_insights(db, days=days)
    return InsightResponse.model_validate(insight)


@router.get("/summary", response_model=InsightSummaryResponse)
async def get_summary_endpoint(
    days: int = Query(7, ge=1, le=30),
    db: AsyncSession = Depends(get_db),
):
    """Get a brief review summary for recent days."""
    from datetime import date, timedelta

    summary = await generate_summary(db, days=days)
    today = date.today()
    return InsightSummaryResponse(
        summary=summary,
        period_start=(today - timedelta(days=days)).isoformat(),
        period_end=today.isoformat(),
    )


@router.get("", response_model=list[InsightResponse])
async def list_insights(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List generated insight reports."""
    result = await db.execute(
        select(Insight)
        .order_by(Insight.created_at.desc())
        .limit(limit)
    )
    insights = result.scalars().all()
    return [InsightResponse.model_validate(i) for i in insights]

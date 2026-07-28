from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.event import (
    DecisionReview,
    EventCreate,
    EventListResponse,
    EventResponse,
    EventUpdate,
)
from app.services.event_service import (
    create_event,
    delete_event,
    get_event,
    list_events,
    review_decision,
    update_event,
)
from app.services.decision_analyzer import analyze_decisions
from app.services.memory_extractor import extract_memories_from_event

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventResponse, status_code=201)
async def create_event_endpoint(
    data: EventCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a life event or decision."""
    if data.type == "decision" and not data.prediction:
        raise HTTPException(
            status_code=422,
            detail="决策类型必须提供 prediction 字段",
        )

    event = await create_event(db, data)

    try:
        await extract_memories_from_event(db, event)
    except Exception:
        pass

    return EventResponse.model_validate(event)


@router.get("", response_model=EventListResponse)
async def list_events_endpoint(
    type: str | None = Query(None, pattern="^(life_event|decision)$"),
    category: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List events with optional filtering."""
    events, total = await list_events(
        db, event_type=type, category=category, limit=limit, offset=offset,
    )
    return EventListResponse(
        items=[EventResponse.model_validate(e) for e in events],
        total=total,
    )


@router.get("/{event_id}", response_model=EventResponse)
async def get_event_endpoint(
    event_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single event by ID."""
    event = await get_event(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="事件不存在")
    return EventResponse.model_validate(event)


@router.put("/{event_id}", response_model=EventResponse)
async def update_event_endpoint(
    event_id: str,
    data: EventUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update an event."""
    event = await update_event(db, event_id, data)
    if not event:
        raise HTTPException(status_code=404, detail="事件不存在")
    return EventResponse.model_validate(event)


@router.delete("/{event_id}", status_code=204)
async def delete_event_endpoint(
    event_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete an event."""
    deleted = await delete_event(db, event_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="事件不存在")


@router.put("/{event_id}/review", response_model=EventResponse)
async def review_decision_endpoint(
    event_id: str,
    data: DecisionReview,
    db: AsyncSession = Depends(get_db),
):
    """Review a decision: fill in actual result."""
    event = await review_decision(
        db, event_id, data.actual_result, data.prediction_accuracy,
    )
    if not event:
        raise HTTPException(status_code=404, detail="决策不存在或类型不是 decision")
    return EventResponse.model_validate(event)


@router.get("/decisions/analyze")
async def analyze_decisions_endpoint(
    db: AsyncSession = Depends(get_db),
):
    """Analyze all decision records for patterns."""
    return await analyze_decisions(db)

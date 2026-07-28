"""Event CRUD service with embedding generation."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate
from app.services.embedding_service import embed_text


async def create_event(db: AsyncSession, data: EventCreate) -> Event:
    event = Event(
        type=data.type,
        category=data.category,
        title=data.title,
        description=data.description,
        event_date=data.event_date.isoformat(),
        end_date=data.end_date.isoformat() if data.end_date else None,
        motivation=data.motivation,
        outcome=data.outcome,
        lessons_learned=data.lessons_learned,
        prediction=data.prediction,
        risk_assessment=data.risk_assessment,
        review_date=data.review_date.isoformat() if data.review_date else None,
        tags=data.tags,
        importance=data.importance,
    )
    db.add(event)
    await db.flush()

    try:
        event.embedding = await embed_text(event.to_text())
    except Exception:
        pass

    await db.commit()
    await db.refresh(event)
    return event


async def get_event(db: AsyncSession, event_id: str) -> Event | None:
    result = await db.execute(select(Event).where(Event.id == event_id))
    return result.scalar_one_or_none()


async def list_events(
    db: AsyncSession,
    event_type: str | None = None,
    category: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Event], int]:
    query = select(Event)
    count_query = select(func.count(Event.id))

    if event_type:
        query = query.where(Event.type == event_type)
        count_query = count_query.where(Event.type == event_type)
    if category:
        query = query.where(Event.category == category)
        count_query = count_query.where(Event.category == category)

    query = query.order_by(Event.event_date.desc()).offset(offset).limit(limit)

    result = await db.execute(query)
    events = result.scalars().all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    return list(events), total


async def update_event(
    db: AsyncSession, event_id: str, data: EventUpdate
) -> Event | None:
    event = await get_event(db, event_id)
    if not event:
        return None

    update_data = data.model_dump(exclude_unset=True)

    # Convert date objects to ISO strings
    for date_field in ("event_date", "end_date", "review_date"):
        if date_field in update_data and update_data[date_field] is not None:
            from datetime import date as date_type
            if isinstance(update_data[date_field], date_type):
                update_data[date_field] = update_data[date_field].isoformat()

    for key, value in update_data.items():
        setattr(event, key, value)

    content_fields = {"title", "description", "motivation", "outcome",
                      "lessons_learned", "prediction", "category"}
    if content_fields & set(update_data.keys()):
        try:
            event.embedding = await embed_text(event.to_text())
        except Exception:
            pass

    await db.commit()
    await db.refresh(event)
    return event


async def delete_event(db: AsyncSession, event_id: str) -> bool:
    event = await get_event(db, event_id)
    if not event:
        return False
    await db.delete(event)
    await db.commit()
    return True


async def review_decision(
    db: AsyncSession, event_id: str, actual_result: str,
    accuracy: float | None = None,
) -> Event | None:
    event = await get_event(db, event_id)
    if not event or event.type != "decision":
        return None

    event.actual_result = actual_result
    if accuracy is not None:
        event.prediction_accuracy = accuracy

    await db.commit()
    await db.refresh(event)
    return event

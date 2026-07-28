from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    type: str = Field(..., pattern="^(life_event|decision)$")
    category: str | None = None
    title: str = Field(..., max_length=500)
    description: str | None = None
    event_date: date
    end_date: date | None = None
    motivation: str | None = None
    outcome: str | None = None
    lessons_learned: str | None = None
    prediction: str | None = None
    risk_assessment: str | None = None
    review_date: date | None = None
    tags: list[str] = []
    importance: int = Field(default=3, ge=1, le=5)


class EventUpdate(BaseModel):
    category: str | None = None
    title: str | None = None
    description: str | None = None
    event_date: date | None = None
    end_date: date | None = None
    motivation: str | None = None
    outcome: str | None = None
    lessons_learned: str | None = None
    prediction: str | None = None
    risk_assessment: str | None = None
    review_date: date | None = None
    tags: list[str] | None = None
    importance: int | None = None


class DecisionReview(BaseModel):
    actual_result: str = Field(..., min_length=1)
    prediction_accuracy: float | None = Field(default=None, ge=0, le=1)


class EventResponse(BaseModel):
    id: str
    user_id: str
    type: str
    category: str | None
    title: str
    description: str | None
    event_date: str
    end_date: str | None
    motivation: str | None
    outcome: str | None
    lessons_learned: str | None
    prediction: str | None
    actual_result: str | None
    risk_assessment: str | None
    prediction_accuracy: float | None
    review_date: str | None
    tags: list | None = None
    importance: int
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class EventListResponse(BaseModel):
    items: list[EventResponse]
    total: int

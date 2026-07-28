from pydantic import BaseModel


class InsightResponse(BaseModel):
    id: str
    user_id: str
    title: str
    content: str
    category: str | None
    period_start: str | None
    period_end: str | None
    source_event_ids: list[str] | None
    source_memory_ids: list[str] | None
    created_at: str

    model_config = {"from_attributes": True}


class InsightSummaryResponse(BaseModel):
    summary: str
    period_start: str
    period_end: str

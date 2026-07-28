from pydantic import BaseModel, Field


class ShortTermItemCreate(BaseModel):
    type: str = Field(..., pattern="^(goal|activity|thought)$")
    content: str = Field(..., min_length=1)
    related_event_id: str | None = None


class ShortTermItemResponse(BaseModel):
    id: str
    user_id: str
    type: str
    content: str
    related_event_id: str | None
    expires_at: str
    created_at: str

    model_config = {"from_attributes": True}


class LongTermMemoryResponse(BaseModel):
    id: str
    user_id: str
    category: str
    content: str
    evidence_type: str
    confidence: float
    source_event_ids: list[str]
    supporting_count: int
    contradicting_count: int
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}

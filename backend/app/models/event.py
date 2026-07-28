import json
import uuid
from datetime import date, datetime

from sqlalchemy import Date, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _json_default(obj):
    """Convert non-serializable objects for JSON storage."""
    if isinstance(obj, (date, datetime)):
        return obj.isoformat()
    if isinstance(obj, uuid.UUID):
        return str(obj)
    return str(obj)


def _json_dumps(value: list) -> str:
    return json.dumps(value, default=_json_default)


def _json_loads(value: str) -> list:
    if not value:
        return []
    return json.loads(value)


class Event(Base):
    __tablename__ = "events"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(String, default="default", index=True)

    # Classification
    type: Mapped[str] = mapped_column(String(20))
    category: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Core content
    title: Mapped[str] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    event_date: Mapped[str] = mapped_column(String(20))  # ISO date string
    end_date: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Reflection fields
    motivation: Mapped[str | None] = mapped_column(Text, nullable=True)
    outcome: Mapped[str | None] = mapped_column(Text, nullable=True)
    lessons_learned: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Decision-specific
    prediction: Mapped[str | None] = mapped_column(Text, nullable=True)
    actual_result: Mapped[str | None] = mapped_column(Text, nullable=True)
    risk_assessment: Mapped[str | None] = mapped_column(Text, nullable=True)
    prediction_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    review_date: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Metadata
    _tags: Mapped[str] = mapped_column("tags", Text, default="[]")
    importance: Mapped[int] = mapped_column(Integer, default=3)

    # Embedding stored as JSON text
    _embedding: Mapped[str | None] = mapped_column("embedding", Text, nullable=True)

    created_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )
    updated_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )

    @property
    def tags(self) -> list:
        return _json_loads(self._tags) if self._tags else []

    @tags.setter
    def tags(self, value: list):
        self._tags = _json_dumps(value)

    @property
    def embedding(self) -> list[float] | None:
        if not self._embedding:
            return None
        return _json_loads(self._embedding)

    @embedding.setter
    def embedding(self, value: list[float] | None):
        self._embedding = _json_dumps(value) if value else None

    @property
    def event_date_dt(self) -> date:
        return date.fromisoformat(self.event_date)

    @event_date_dt.setter
    def event_date_dt(self, value: date):
        self.event_date = value.isoformat()

    def to_text(self) -> str:
        parts = [f"事件: {self.title}"]
        if self.description:
            parts.append(f"描述: {self.description}")
        if self.motivation:
            parts.append(f"动机: {self.motivation}")
        if self.outcome:
            parts.append(f"结果: {self.outcome}")
        if self.lessons_learned:
            parts.append(f"教训: {self.lessons_learned}")
        if self.prediction:
            parts.append(f"预测: {self.prediction}")
        if self.category:
            parts.append(f"分类: {self.category}")
        parts.append(f"日期: {self.event_date}")
        return "\n".join(parts)

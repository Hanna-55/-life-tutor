import json
import uuid
from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Insight(Base):
    __tablename__ = "insights"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(String, default="default", index=True)

    title: Mapped[str] = mapped_column(String(500))
    content: Mapped[str] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(String(50), nullable=True)

    period_start: Mapped[str | None] = mapped_column(String(20), nullable=True)
    period_end: Mapped[str | None] = mapped_column(String(20), nullable=True)

    _source_event_ids: Mapped[str | None] = mapped_column(
        "source_event_ids", Text, nullable=True
    )
    _source_memory_ids: Mapped[str | None] = mapped_column(
        "source_memory_ids", Text, nullable=True
    )

    created_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )

    @property
    def source_event_ids(self) -> list[str] | None:
        if not self._source_event_ids:
            return None
        return json.loads(self._source_event_ids)

    @source_event_ids.setter
    def source_event_ids(self, value: list[str] | None):
        self._source_event_ids = json.dumps(value) if value else None

    @property
    def source_memory_ids(self) -> list[str] | None:
        if not self._source_memory_ids:
            return None
        return json.loads(self._source_memory_ids)

    @source_memory_ids.setter
    def source_memory_ids(self, value: list[str] | None):
        self._source_memory_ids = json.dumps(value) if value else None

import uuid
from datetime import datetime

from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _json_dumps(value: list) -> str:
    import json
    return json.dumps([str(v) if isinstance(v, uuid.UUID) else v for v in value])


def _json_loads(value: str) -> list:
    import json
    if not value:
        return []
    return json.loads(value)


def _embedding_dumps(value: list[float]) -> str:
    import json
    return json.dumps(value)


def _embedding_loads(value: str) -> list[float]:
    import json
    return json.loads(value) if value else []


class LongTermMemory(Base):
    __tablename__ = "long_term_memories"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(String, default="default", index=True)

    category: Mapped[str] = mapped_column(String(30))
    content: Mapped[str] = mapped_column(Text)
    evidence_type: Mapped[str] = mapped_column(String(10))
    confidence: Mapped[float] = mapped_column(Float, default=0.5)

    _source_event_ids: Mapped[str] = mapped_column("source_event_ids", Text, default="[]")

    supporting_count: Mapped[int] = mapped_column(Integer, default=1)
    contradicting_count: Mapped[int] = mapped_column(Integer, default=0)

    _embedding: Mapped[str | None] = mapped_column("embedding", Text, nullable=True)

    created_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )
    updated_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )

    @property
    def source_event_ids(self) -> list[str]:
        return _json_loads(self._source_event_ids)

    @source_event_ids.setter
    def source_event_ids(self, value: list[str]):
        self._source_event_ids = _json_dumps(value)

    @property
    def embedding(self) -> list[float] | None:
        if not self._embedding:
            return None
        return _embedding_loads(self._embedding)

    @embedding.setter
    def embedding(self, value: list[float] | None):
        self._embedding = _embedding_dumps(value) if value else None


class ShortTermItem(Base):
    __tablename__ = "short_term_items"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(String, default="default", index=True)

    type: Mapped[str] = mapped_column(String(20))
    content: Mapped[str] = mapped_column(Text)

    related_event_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    expires_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )

    _embedding: Mapped[str | None] = mapped_column("embedding", Text, nullable=True)

    created_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )

    @property
    def embedding(self) -> list[float] | None:
        if not self._embedding:
            return None
        return _embedding_loads(self._embedding)

    @embedding.setter
    def embedding(self, value: list[float] | None):
        self._embedding = _embedding_dumps(value) if value else None

"""Conversation and message models."""

import json
import uuid
from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(String, default="default", index=True)
    title: Mapped[str] = mapped_column(String(200), default="新对话")

    _messages: Mapped[str] = mapped_column("messages", Text, default="[]")

    created_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )
    updated_at: Mapped[str] = mapped_column(
        String(30), default=lambda: datetime.utcnow().isoformat()
    )

    @property
    def messages(self) -> list[dict]:
        if not self._messages:
            return []
        return json.loads(self._messages)

    @messages.setter
    def messages(self, value: list[dict]):
        self._messages = json.dumps(value, ensure_ascii=False)
        self.updated_at = datetime.utcnow().isoformat()

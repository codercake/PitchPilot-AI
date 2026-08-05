from typing import Optional
"""
PitchPilot AI — AI Usage Model

Tracks every AI generation request for analytics, billing, and rate limiting.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AIUsage(Base):
    __tablename__ = "ai_usages"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    org_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    feature: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="proposal_generator | email_generator",
    )
    model_used: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="gpt-4o",
    )
    prompt_tokens: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    completion_tokens: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    total_tokens: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    cost_usd: Mapped[float] = mapped_column(
        Numeric(10, 6),
        nullable=False,
        default=0.0,
    )
    input_summary: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Brief summary of the input for analytics",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # ---- Relationships ----
    user = relationship("User", back_populates="ai_usages")

    # ---- Indexes ----
    __table_args__ = (
        Index("ix_ai_usages_user_feature", "user_id", "feature"),
        Index("ix_ai_usages_created_at", "created_at"),
        Index("ix_ai_usages_org_id", "org_id"),
    )

    def __repr__(self) -> str:
        return f"<AIUsage {self.feature} ({self.total_tokens} tokens)>"

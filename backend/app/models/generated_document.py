from typing import Optional
"""
PitchPilot AI — Generated Document Model

Stores AI-generated content (proposals, emails) for history and re-use.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class GeneratedDocument(Base):
    __tablename__ = "generated_documents"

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
    doc_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="proposal | email | invoice_pdf",
    )
    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    input_params: Mapped[Optional[str]] = mapped_column(
        Text,  # JSON string of generation parameters
        nullable=True,
    )
    metadata_json: Mapped[Optional[str]] = mapped_column(
        Text,  # Additional metadata as JSON
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # ---- Relationships ----
    user = relationship("User", back_populates="generated_documents")

    # ---- Indexes ----
    __table_args__ = (
        Index("ix_generated_docs_user_type", "user_id", "doc_type"),
        Index("ix_generated_docs_created_at", "created_at"),
        Index("ix_generated_docs_org_id", "org_id"),
    )

    def __repr__(self) -> str:
        return f"<GeneratedDocument {self.doc_type}: {self.title[:50]}>"

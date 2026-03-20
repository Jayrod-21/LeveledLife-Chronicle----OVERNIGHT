# LeveledLife Chronicle — Narrative Entry Model (P1-03h)
# Version: v0.2.0
#
# Stores AI-generated autobiography/narrative prose.
# Generated weekly by aggregating the last 30 days of journal summaries
# and writing them up in third-person epic style.

import uuid
from datetime import datetime, date

from sqlalchemy import Text, DateTime, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class NarrativeEntry(Base):
    """
    An AI-generated narrative/autobiography entry.

    These are created by the weekly batch job that aggregates recent
    journal summaries and generates 3-5 paragraphs of third-person
    epic prose (e.g., "In the spring of 2026, he continued to build...").

    Attributes:
        id: Unique narrative ID.
        user_id: The user this narrative is about.
        content: The full generated narrative text.
        date_range_start: Start of the period this narrative covers.
        date_range_end: End of the period this narrative covers.
        created_at: When the narrative was generated.
    """
    __tablename__ = "narrative_entries"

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
        comment="The user this narrative is about",
    )

    # The generated narrative text (third-person epic prose)
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="AI-generated narrative/autobiography text",
    )

    # Date range this narrative covers
    date_range_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="Start date of the period this narrative covers",
    )
    date_range_end: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="End date of the period this narrative covers",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="When this narrative was generated",
    )

    # Relationship back to the user
    user: Mapped["User"] = relationship(back_populates="narrative_entries")

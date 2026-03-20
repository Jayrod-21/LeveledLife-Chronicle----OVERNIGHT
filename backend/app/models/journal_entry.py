# LeveledLife Chronicle — Journal Entry Model (P1-03e)
# Version: v0.2.0
#
# Stores voice journal entries and their AI analysis results.
# Pipeline: voice recording → Whisper transcription → Claude analysis → XP extraction.

import uuid
from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class JournalEntry(Base):
    """
    A single journal entry, typically created from a voice recording.

    The analysis field stores the structured output from Claude Sonnet:
    {
        "tone": "motivated",
        "emotion_score": {"positive": 0.8, "negative": 0.1, "neutral": 0.1},
        "themes": ["productivity", "learning"],
        "achievements": [
            {
                "description": "Completed Python certification",
                "skill_domain": "Technical",
                "suggested_xp": 150,
                "confidence": 0.9
            }
        ],
        "summary": "Two sentence summary of the entry."
    }

    Attributes:
        id: Unique entry ID.
        user_id: The user who created this entry.
        voice_url: Path or URL to the original audio file.
        transcript: Raw text from Whisper transcription.
        analysis: JSONB output from Claude Sonnet analysis.
        created_at: When the entry was recorded.
    """
    __tablename__ = "journal_entries"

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
        comment="The user who created this journal entry",
    )

    # Path to the stored audio file (local path or cloud URL in future)
    voice_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Path/URL to the original voice recording",
    )

    # Raw transcript from Whisper API
    transcript: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Raw transcript text from Whisper API",
    )

    # Structured AI analysis output from Claude Sonnet
    analysis: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        comment="Structured analysis JSON from Claude (tone, themes, achievements)",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,  # Index for timeline queries
        comment="When the journal entry was created",
    )

    # Relationship back to the user
    user: Mapped["User"] = relationship(back_populates="journal_entries")

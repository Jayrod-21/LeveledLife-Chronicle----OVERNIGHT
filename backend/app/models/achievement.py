# LeveledLife Chronicle — Achievement Model (P1-03f)
# Version: v0.2.0
#
# Tracks achievements detected from journal entries, questionnaires,
# or manual logging. Achievements with confidence > 0.7 are prompted
# to the user; lower confidence ones are queued for weekly review.

import uuid
from datetime import datetime

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Achievement(Base):
    """
    A confirmed or pending achievement earned by the user.

    Achievements can come from multiple sources:
    - "journal": auto-detected from journal entry analysis
    - "questionnaire": derived from daily/weekly check-ins
    - "manual": user-logged directly

    Attributes:
        id: Unique achievement ID.
        user_id: The user who earned this achievement.
        title: Short achievement title (e.g., "First Python Script").
        description: Detailed description of what was accomplished.
        xp_awarded: How much XP this achievement grants.
        skill_domain: Which skill domain this maps to (e.g., "Technical").
        source: Where the achievement was detected ("journal", "questionnaire", "manual").
        confidence: AI confidence score (0-1) — only relevant for journal-detected.
        confirmed_at: Null if pending user confirmation; timestamp if confirmed.
        created_at: When the achievement was first detected.
    """
    __tablename__ = "achievements"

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
        comment="The user who earned this achievement",
    )

    # Short display title
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="Achievement title (e.g., 'First Pull Request Merged')",
    )

    # Longer description of what was accomplished
    description: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
        comment="Detailed description of the achievement",
    )

    # XP reward for this achievement
    xp_awarded: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="XP granted when this achievement is confirmed",
    )

    # Which skill domain does this feed into
    skill_domain: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        comment="Skill domain this achievement maps to",
    )

    # Where the achievement came from
    source: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="manual",
        comment="Source: 'journal', 'questionnaire', or 'manual'",
    )

    # AI confidence (0.0 to 1.0) — only meaningful for AI-detected achievements
    confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        default=None,
        comment="AI confidence score (0-1); null for manual achievements",
    )

    # Null = not yet confirmed; has a timestamp = user confirmed it
    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
        default=None,
        comment="Timestamp when user confirmed; null if pending",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="When the achievement was first detected",
    )

    # Relationship back to the user
    user: Mapped["User"] = relationship(back_populates="achievements")

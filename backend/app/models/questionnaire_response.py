# LeveledLife Chronicle — Questionnaire Response Model (P1-03g)
# Version: v0.2.0
#
# Stores daily check-in and weekly review questionnaire submissions.
# Each response generates XP that feeds into the gamification engine.

import uuid
from datetime import datetime

from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class QuestionnaireResponse(Base):
    """
    A completed questionnaire submission (daily or weekly).

    The responses JSONB field stores the full question/answer pairs:
    {
        "questions": [
            {"id": "q1", "text": "What did you accomplish today?", "answer": "..."},
            {"id": "q2", "text": "Energy level (1-10)?", "answer": 7}
        ]
    }

    Attributes:
        id: Unique response ID.
        user_id: The user who submitted this response.
        response_type: "daily" or "weekly".
        responses: JSONB blob of question/answer pairs.
        xp_generated: Total XP awarded from this submission.
        created_at: When the questionnaire was submitted.
    """
    __tablename__ = "questionnaire_responses"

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
        comment="The user who submitted this questionnaire",
    )

    # "daily" for short daily check-ins, "weekly" for in-depth reviews
    response_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Questionnaire type: 'daily' or 'weekly'",
    )

    # Full question/answer data stored as flexible JSON
    responses: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        comment="JSONB of question/answer pairs",
    )

    # Total XP generated from this questionnaire submission
    xp_generated: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Total XP awarded from this questionnaire",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
        comment="When the questionnaire was submitted",
    )

    # Relationship back to the user
    user: Mapped["User"] = relationship(back_populates="questionnaire_responses")

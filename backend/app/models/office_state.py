# LeveledLife Chronicle — Office State Model (P1-03i)
# Version: v0.2.0
#
# Tracks the state of the user's interactive Japanese minimalist office.
# Unlocked items and room configuration are stored as JSONB for flexibility.

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class OfficeState(Base):
    """
    Stores the state of the user's virtual office environment.

    The office starts as an empty Japanese minimalist room and upgrades
    as the user levels up skills. Items unlock based on skill milestones.

    unlocked_items example:
    {
        "bookshelf": {"unlocked_at": "2026-03-20", "trigger": "Learning level 5"},
        "whiteboard": {"unlocked_at": "2026-03-25", "trigger": "Strategy level 3"}
    }

    room_config example:
    {
        "theme": "default",
        "layout": "standard",
        "item_positions": {"bookshelf": {"x": 100, "y": 200}}
    }

    Attributes:
        id: Unique state ID.
        user_id: The user whose office this is.
        unlocked_items: JSONB of items the user has unlocked.
        room_config: JSONB of room layout and customization.
        updated_at: Last time the office state changed.
    """
    __tablename__ = "office_state"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # One-to-one: each user has one office
        index=True,
        comment="The user whose office this is",
    )

    # Items the user has unlocked in their office
    unlocked_items: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        comment="JSONB of unlocked office items and their triggers",
    )

    # Room layout and customization settings
    room_config: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        comment="JSONB of room layout, theme, and item positions",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Last time the office state was modified",
    )

    # Relationship back to the user
    user: Mapped["User"] = relationship(back_populates="office_state")

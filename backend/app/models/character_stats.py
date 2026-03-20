# LeveledLife Chronicle — Character Stats Model (P1-03b)
# Version: v0.2.0
#
# Stores the user's global RPG stats: level, XP, class, and subclass.
# Updated whenever XP is gained or class is recalculated.

import uuid
from datetime import datetime

from sqlalchemy import String, Integer, BigInteger, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class CharacterStats(Base):
    """
    Stores the global character-level stats for a user.

    This is the "character sheet" — level, total XP, and auto-assigned class.
    One row per user (one-to-one relationship with users table).

    Attributes:
        id: Unique row ID (UUID).
        user_id: Foreign key linking to the users table.
        global_level: The user's overall character level (starts at 1).
        global_xp: Total accumulated XP across all sources.
        character_class: Auto-assigned class based on dominant skills
                         (e.g., "Sovereign", "Architect", "Scholar").
        subclass: Unlocked when a single skill tree exceeds 40% of domain XP.
        updated_at: Last time stats were recalculated.
    """
    __tablename__ = "character_stats"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Foreign key to users table — every stats row belongs to exactly one user
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # One-to-one: each user has exactly one stats row
        index=True,
        comment="The user these stats belong to",
    )

    # Global character level (no cap — grows forever)
    global_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        comment="User's overall character level",
    )

    # Total XP accumulated from all sources (journal, quests, manual logs)
    global_xp: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        default=0,
        comment="Total XP accumulated across all sources",
    )

    # Auto-assigned class name based on dominant skill domains
    # Options: Sovereign, Architect, Scholar, Vanguard, Phantom, Artisan
    character_class: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        default=None,
        comment="Auto-assigned class (e.g., Sovereign, Architect)",
    )

    # Subclass unlocks when a single skill tree exceeds 40% of its domain XP
    subclass: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        default=None,
        comment="Subclass unlocked at skill dominance threshold",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Last time character stats were recalculated",
    )

    # Relationship back to the user
    user: Mapped["User"] = relationship(back_populates="character_stats")

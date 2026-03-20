# LeveledLife Chronicle — Skill Model (P1-03c)
# Version: v0.2.0
#
# Represents an individual skill that a user is leveling up.
# Each skill belongs to a domain (e.g., "Technical", "Fitness")
# and sits within a skill tree hierarchy defined by tree_path.

import uuid
from datetime import datetime

from sqlalchemy import String, Integer, BigInteger, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Skill(Base):
    """
    A single skill that the user can gain XP in and level up.

    Skills are organized by domain and can be nested in a tree structure
    via the tree_path field (e.g., "Technical/Data Analysis/Statistical Modeling").

    Attributes:
        id: Unique skill ID.
        user_id: The user who owns this skill.
        domain: Top-level skill category (e.g., "Technical", "Fitness").
        name: The specific skill name (e.g., "Python Programming").
        level: Current level of this skill (starts at 1).
        xp: Total XP accumulated in this skill.
        tree_path: Hierarchical path in the skill tree (slash-separated).
        created_at: When this skill was first added.
        updated_at: Last XP gain or level-up.
    """
    __tablename__ = "skills"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Every skill belongs to a user
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="The user who owns this skill",
    )

    # Domain is the top-level category: Business, Technical, Fitness, etc.
    domain: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
        comment="Skill domain (e.g., Technical, Fitness, Creative)",
    )

    # Human-readable skill name
    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="Skill name (e.g., Python Programming, Weight Training)",
    )

    # Current skill level — starts at 1, no cap
    level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        comment="Current skill level",
    )

    # Total XP accumulated in this specific skill
    xp: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        default=0,
        comment="Total XP in this skill",
    )

    # Hierarchical path for tree positioning
    # Example: "Technical/Data Analysis/Statistical Modeling"
    tree_path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Slash-separated path in the skill tree hierarchy",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    # Relationship back to the user
    user: Mapped["User"] = relationship(back_populates="skills")

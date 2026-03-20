# LeveledLife Chronicle — Skill Tree Model (P1-03d)
# Version: v0.2.0
#
# Stores the full skill tree structure for a domain as a JSONB blob.
# Each user has one tree per domain (e.g., one "Technical" tree, one "Fitness" tree).
# The tree_data JSON contains node definitions, connections, and unlock states.

import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class SkillTree(Base):
    """
    Stores the hierarchical structure of a skill tree for a specific domain.

    The tree_data JSONB field contains the full tree definition:
    - nodes: array of skill nodes with IDs, names, XP requirements, positions
    - edges: connections between nodes (parent-child and synergy links)
    - unlock_states: which nodes are unlocked, locked, or in-progress

    Attributes:
        id: Unique tree ID.
        user_id: The user who owns this tree.
        domain: The skill domain this tree represents (e.g., "Technical").
        tree_data: JSONB blob containing the full tree structure.
        updated_at: Last time the tree was modified.
    """
    __tablename__ = "skill_trees"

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
        comment="The user who owns this skill tree",
    )

    # Domain this tree belongs to (matches Skill.domain)
    domain: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Skill domain (e.g., Technical, Fitness)",
    )

    # Full tree structure stored as JSON — flexible schema for infinite branching
    tree_data: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        comment="JSONB tree structure: nodes, edges, unlock states",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    # Relationship back to the user
    user: Mapped["User"] = relationship(back_populates="skill_trees")

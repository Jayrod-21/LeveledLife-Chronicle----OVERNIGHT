# LeveledLife Chronicle — User Model (P1-03a)
# Version: v0.2.0
#
# The users table stores basic identity info for each player.
# Even in v1 single-user mode, we use a UUID user_id so the
# schema is ready for multi-user expansion in v2.

import uuid
from datetime import datetime

from sqlalchemy import String, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class User(Base):
    """
    Represents a player/user in the system.

    Attributes:
        id: Unique UUID for the user (primary key).
        display_name: The name shown in the UI (e.g., "Player One").
        avatar_config: JSON blob storing avatar customization choices
                       (skin tone, hair style, gender expression, etc.).
        created_at: Timestamp when the user was first created.
        updated_at: Timestamp of the last profile update.
    """
    __tablename__ = "users"

    # Primary key — UUID type ensures globally unique IDs
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique user identifier",
    )

    # Display name shown in the UI and status screen
    display_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="Player One",
        comment="User's display name in the app",
    )

    # Avatar customization stored as JSON (skin tone, hair, etc.)
    avatar_config: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        default=None,
        comment="JSON blob of avatar customization settings",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="When the user account was created",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Last time the user profile was updated",
    )

    # ---- Relationships ----
    # One user has one set of character stats
    character_stats: Mapped["CharacterStats"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    # One user has many skills
    skills: Mapped[list["Skill"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    # One user has many skill trees
    skill_trees: Mapped[list["SkillTree"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    # One user has many journal entries
    journal_entries: Mapped[list["JournalEntry"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    # One user has many achievements
    achievements: Mapped[list["Achievement"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    # One user has many questionnaire responses
    questionnaire_responses: Mapped[list["QuestionnaireResponse"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    # One user has many narrative entries
    narrative_entries: Mapped[list["NarrativeEntry"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    # One user has one office state
    office_state: Mapped["OfficeState"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

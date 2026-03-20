# LeveledLife Chronicle — SQLAlchemy Base Model
# Version: v0.2.0
#
# All database models inherit from this Base class.
# Alembic uses this Base.metadata to detect schema changes.

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM models in the project.

    Every model class (User, CharacterStats, Skill, etc.) inherits from this.
    SQLAlchemy uses this to track all tables and generate migrations.
    """
    pass

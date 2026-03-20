"""Initial schema — all core tables for LeveledLife Chronicle v0.2.0

Revision ID: 001_initial
Revises: None
Create Date: 2026-03-20

Creates all 9 core tables:
- users: Player identity and avatar config
- character_stats: Global level, XP, class, subclass
- skills: Individual skill levels and XP
- skill_trees: Hierarchical skill tree structures (JSONB)
- journal_entries: Voice journal transcripts and AI analysis
- achievements: Detected and confirmed achievements
- questionnaire_responses: Daily/weekly questionnaire submissions
- narrative_entries: AI-generated autobiography prose
- office_state: Virtual office unlocked items and layout
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

# Revision identifiers used by Alembic
revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ==========================================
    # USERS TABLE (P1-03a)
    # Core identity table — all other tables reference this via user_id
    # ==========================================
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, comment="Unique user identifier"),
        sa.Column("display_name", sa.String(100), nullable=False, server_default="Player One", comment="User's display name"),
        sa.Column("avatar_config", JSONB, nullable=True, comment="Avatar customization settings JSON"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="Account creation timestamp"),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="Last profile update timestamp"),
    )

    # ==========================================
    # CHARACTER STATS TABLE (P1-03b)
    # One-to-one with users — stores global RPG stats
    # ==========================================
    op.create_table(
        "character_stats",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, comment="Owner user"),
        sa.Column("global_level", sa.Integer, nullable=False, server_default="1", comment="Overall character level"),
        sa.Column("global_xp", sa.BigInteger, nullable=False, server_default="0", comment="Total accumulated XP"),
        sa.Column("character_class", sa.String(50), nullable=True, comment="Auto-assigned class"),
        sa.Column("subclass", sa.String(50), nullable=True, comment="Subclass unlocked at threshold"),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="Last recalculation timestamp"),
    )
    op.create_index("ix_character_stats_user_id", "character_stats", ["user_id"])

    # ==========================================
    # SKILLS TABLE (P1-03c)
    # Individual skills with XP and level tracking
    # ==========================================
    op.create_table(
        "skills",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="Owner user"),
        sa.Column("domain", sa.String(100), nullable=False, comment="Skill domain"),
        sa.Column("name", sa.String(200), nullable=False, comment="Skill name"),
        sa.Column("level", sa.Integer, nullable=False, server_default="1", comment="Current skill level"),
        sa.Column("xp", sa.BigInteger, nullable=False, server_default="0", comment="Total skill XP"),
        sa.Column("tree_path", sa.String(500), nullable=True, comment="Slash-separated tree path"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_skills_user_id", "skills", ["user_id"])
    op.create_index("ix_skills_domain", "skills", ["domain"])

    # ==========================================
    # SKILL TREES TABLE (P1-03d)
    # Stores full tree structures as JSONB per domain
    # ==========================================
    op.create_table(
        "skill_trees",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="Owner user"),
        sa.Column("domain", sa.String(100), nullable=False, comment="Skill domain"),
        sa.Column("tree_data", JSONB, nullable=False, server_default="{}", comment="Full tree structure JSON"),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_skill_trees_user_id", "skill_trees", ["user_id"])

    # ==========================================
    # JOURNAL ENTRIES TABLE (P1-03e)
    # Voice journal transcripts and AI analysis output
    # ==========================================
    op.create_table(
        "journal_entries",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="Owner user"),
        sa.Column("voice_url", sa.String(500), nullable=True, comment="Path to voice recording"),
        sa.Column("transcript", sa.Text, nullable=True, comment="Whisper transcript"),
        sa.Column("analysis", JSONB, nullable=True, comment="Claude analysis JSON"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="Entry creation timestamp"),
    )
    op.create_index("ix_journal_entries_user_id", "journal_entries", ["user_id"])
    op.create_index("ix_journal_entries_created_at", "journal_entries", ["created_at"])

    # ==========================================
    # ACHIEVEMENTS TABLE (P1-03f)
    # Detected and confirmed achievements with XP rewards
    # ==========================================
    op.create_table(
        "achievements",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="Owner user"),
        sa.Column("title", sa.String(200), nullable=False, comment="Achievement title"),
        sa.Column("description", sa.String(1000), nullable=True, comment="Achievement description"),
        sa.Column("xp_awarded", sa.Integer, nullable=False, server_default="0", comment="XP reward"),
        sa.Column("skill_domain", sa.String(100), nullable=True, comment="Related skill domain"),
        sa.Column("source", sa.String(50), nullable=False, server_default="manual", comment="Source: journal/questionnaire/manual"),
        sa.Column("confidence", sa.Float, nullable=True, comment="AI confidence score 0-1"),
        sa.Column("confirmed_at", sa.DateTime, nullable=True, comment="User confirmation timestamp"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_achievements_user_id", "achievements", ["user_id"])

    # ==========================================
    # QUESTIONNAIRE RESPONSES TABLE (P1-03g)
    # Daily check-in and weekly review submissions
    # ==========================================
    op.create_table(
        "questionnaire_responses",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="Owner user"),
        sa.Column("response_type", sa.String(20), nullable=False, comment="daily or weekly"),
        sa.Column("responses", JSONB, nullable=False, server_default="{}", comment="Question/answer pairs JSON"),
        sa.Column("xp_generated", sa.Integer, nullable=False, server_default="0", comment="XP from this submission"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_questionnaire_responses_user_id", "questionnaire_responses", ["user_id"])
    op.create_index("ix_questionnaire_responses_created_at", "questionnaire_responses", ["created_at"])

    # ==========================================
    # NARRATIVE ENTRIES TABLE (P1-03h)
    # AI-generated autobiography prose
    # ==========================================
    op.create_table(
        "narrative_entries",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="Owner user"),
        sa.Column("content", sa.Text, nullable=False, comment="Generated narrative text"),
        sa.Column("date_range_start", sa.Date, nullable=False, comment="Period start date"),
        sa.Column("date_range_end", sa.Date, nullable=False, comment="Period end date"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_narrative_entries_user_id", "narrative_entries", ["user_id"])

    # ==========================================
    # OFFICE STATE TABLE (P1-03i)
    # Virtual office items and room configuration
    # ==========================================
    op.create_table(
        "office_state",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, comment="Owner user"),
        sa.Column("unlocked_items", JSONB, nullable=False, server_default="{}", comment="Unlocked items JSON"),
        sa.Column("room_config", JSONB, nullable=False, server_default="{}", comment="Room layout JSON"),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_office_state_user_id", "office_state", ["user_id"])


def downgrade() -> None:
    # Drop tables in reverse order (respect foreign key dependencies)
    op.drop_table("office_state")
    op.drop_table("narrative_entries")
    op.drop_table("questionnaire_responses")
    op.drop_table("achievements")
    op.drop_table("journal_entries")
    op.drop_table("skill_trees")
    op.drop_table("skills")
    op.drop_table("character_stats")
    op.drop_table("users")

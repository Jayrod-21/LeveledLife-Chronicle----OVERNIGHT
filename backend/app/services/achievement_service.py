# LeveledLife Chronicle — Achievement Service (P2-07, P2-08)
# Version: v0.3.0
#
# Manages achievement detection, creation, and confirmation.
# Achievements are XP-rewarding milestones auto-detected from
# journal entries or manually logged by the user.

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.achievement import Achievement
from app.services.leveling_service import log_xp


# ---- Rule-Based Achievement Detection (Placeholder until AI in Phase 3) ----
# These are simple threshold-based rules that detect achievements
# without needing the AI pipeline. They serve as a scaffold.
ACHIEVEMENT_RULES = [
    {
        "id": "first_journal",
        "title": "First Entry",
        "description": "Recorded your first journal entry",
        "condition_type": "journal_count",
        "threshold": 1,
        "xp_reward": 50,
        "skill_domain": None,
    },
    {
        "id": "streak_3",
        "title": "Three Day Streak",
        "description": "Journaled for 3 consecutive days",
        "condition_type": "journal_streak",
        "threshold": 3,
        "xp_reward": 100,
        "skill_domain": None,
    },
    {
        "id": "streak_7",
        "title": "Weekly Warrior",
        "description": "Journaled for 7 consecutive days",
        "condition_type": "journal_streak",
        "threshold": 7,
        "xp_reward": 250,
        "skill_domain": None,
    },
    {
        "id": "level_5",
        "title": "Rising Power",
        "description": "Reached global level 5",
        "condition_type": "global_level",
        "threshold": 5,
        "xp_reward": 200,
        "skill_domain": None,
    },
    {
        "id": "level_10",
        "title": "Double Digits",
        "description": "Reached global level 10",
        "condition_type": "global_level",
        "threshold": 10,
        "xp_reward": 500,
        "skill_domain": None,
    },
    {
        "id": "first_skill_5",
        "title": "Skill Sharpened",
        "description": "Reached level 5 in any skill",
        "condition_type": "skill_level",
        "threshold": 5,
        "xp_reward": 150,
        "skill_domain": None,
    },
    {
        "id": "quest_complete_10",
        "title": "Dedicated Responder",
        "description": "Completed 10 daily questionnaires",
        "condition_type": "questionnaire_count",
        "threshold": 10,
        "xp_reward": 200,
        "skill_domain": None,
    },
]


def create_achievement(
    db: Session,
    user_id: uuid.UUID,
    title: str,
    description: str,
    xp_awarded: int,
    skill_domain: Optional[str] = None,
    source: str = "manual",
    confidence: Optional[float] = None,
    auto_confirm: bool = False,
) -> Achievement:
    """
    Create a new achievement record for a user.

    If auto_confirm is True, the achievement is immediately confirmed
    and XP is awarded. Otherwise, it sits in pending state until
    the user confirms it.

    Args:
        db: Database session.
        user_id: The user's UUID.
        title: Short achievement title.
        description: Detailed description.
        xp_awarded: XP reward for this achievement.
        skill_domain: Optional skill domain this maps to.
        source: "manual", "journal", or "questionnaire".
        confidence: AI confidence score (0-1) for journal-detected achievements.
        auto_confirm: If True, immediately confirm and award XP.

    Returns:
        The created Achievement object.
    """
    achievement = Achievement(
        user_id=user_id,
        title=title,
        description=description,
        xp_awarded=xp_awarded,
        skill_domain=skill_domain,
        source=source,
        confidence=confidence,
        confirmed_at=datetime.utcnow() if auto_confirm else None,
    )
    db.add(achievement)
    db.commit()
    db.refresh(achievement)

    # If auto-confirmed, award the XP immediately
    if auto_confirm and xp_awarded > 0:
        log_xp(
            db=db,
            user_id=user_id,
            xp_amount=xp_awarded,
            skill_domain=skill_domain,
            skill_name=None,
            source="achievement",
        )

    return achievement


def confirm_achievement(db: Session, achievement_id: uuid.UUID, user_id: uuid.UUID) -> Optional[dict]:
    """
    Confirm a pending achievement and award its XP.

    Args:
        db: Database session.
        achievement_id: The achievement to confirm.
        user_id: The user confirming (must match achievement owner).

    Returns:
        Dict with achievement info and XP result, or None if not found.
    """
    achievement = db.query(Achievement).filter(
        Achievement.id == achievement_id,
        Achievement.user_id == user_id,
    ).first()

    if not achievement:
        return None

    # Don't re-confirm already confirmed achievements
    if achievement.confirmed_at is not None:
        return {"achievement": achievement, "already_confirmed": True}

    # Mark as confirmed
    achievement.confirmed_at = datetime.utcnow()
    db.commit()

    # Award XP
    xp_result = None
    if achievement.xp_awarded > 0:
        xp_result = log_xp(
            db=db,
            user_id=user_id,
            xp_amount=achievement.xp_awarded,
            skill_domain=achievement.skill_domain,
            skill_name=None,
            source="achievement",
        )

    return {
        "achievement_id": str(achievement.id),
        "title": achievement.title,
        "xp_awarded": achievement.xp_awarded,
        "xp_result": xp_result,
    }


def get_pending_achievements(db: Session, user_id: uuid.UUID) -> list[Achievement]:
    """
    Get all unconfirmed achievements for a user.

    Returns:
        List of Achievement objects where confirmed_at is None.
    """
    return (
        db.query(Achievement)
        .filter(Achievement.user_id == user_id, Achievement.confirmed_at.is_(None))
        .order_by(Achievement.created_at.desc())
        .all()
    )


def get_confirmed_achievements(db: Session, user_id: uuid.UUID) -> list[Achievement]:
    """
    Get all confirmed achievements for a user, most recent first.

    Returns:
        List of confirmed Achievement objects.
    """
    return (
        db.query(Achievement)
        .filter(Achievement.user_id == user_id, Achievement.confirmed_at.isnot(None))
        .order_by(Achievement.confirmed_at.desc())
        .all()
    )

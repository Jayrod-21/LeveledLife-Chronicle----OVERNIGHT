# LeveledLife Chronicle — Gamification API Endpoints (P2-06, P2-07, P2-10, P2-12)
# Version: v0.3.0
#
# All gamification-related endpoints: XP logging, character status,
# achievements, and questionnaires.

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.config import settings
from app.core.database import get_db
from app.models.character_stats import CharacterStats
from app.models.skill import Skill
from app.models.achievement import Achievement
from app.models.user import User
from app.schemas.gamification import (
    XPLogRequest,
    XPLogResponse,
    CharacterStatusResponse,
    SkillSummary,
    AchievementCreate,
    AchievementResponse,
    AchievementConfirmResponse,
    QuestionnaireSubmitRequest,
    QuestionnaireSubmitResponse,
)
from app.services.leveling_service import log_xp, get_or_create_character_stats
from app.services.xp_service import calculate_xp_progress
from app.services.achievement_service import (
    create_achievement,
    confirm_achievement,
    get_pending_achievements,
    get_confirmed_achievements,
)
from app.services.questionnaire_service import (
    get_questionnaire_template,
    submit_questionnaire,
)

# Create the router for gamification endpoints
router = APIRouter(tags=["gamification"])


def get_default_user_id() -> uuid.UUID:
    """
    Get the default user ID for v1 single-user mode.
    In v2 multi-user mode, this will be replaced by JWT auth.
    """
    return uuid.UUID(settings.default_user_id)


def ensure_default_user(db: Session) -> uuid.UUID:
    """
    Ensure the default user exists in the database.
    Creates the user and character stats if they don't exist.
    """
    user_id = get_default_user_id()
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        user = User(
            id=user_id,
            display_name=settings.default_user_display_name,
        )
        db.add(user)
        db.commit()
    # Also ensure character stats exist
    get_or_create_character_stats(db, user_id)
    return user_id


# ---- XP Endpoints ----

@router.post("/xp/log", response_model=XPLogResponse)
def log_xp_endpoint(
    request: XPLogRequest,
    db: Session = Depends(get_db),
) -> dict:
    """
    Log XP for the current user.

    Awards XP to both global stats and (optionally) a specific skill.
    Returns level-up info and class change notifications.
    """
    user_id = ensure_default_user(db)
    result = log_xp(
        db=db,
        user_id=user_id,
        xp_amount=request.xp_amount,
        skill_domain=request.skill_domain,
        skill_name=request.skill_name,
        source=request.source,
    )
    return result


# ---- Character Status ----

@router.get("/character/status", response_model=CharacterStatusResponse)
def get_character_status(db: Session = Depends(get_db)) -> dict:
    """
    Get the full character status for the current user.

    Returns global level, class, XP progress, top skills,
    and recent achievements — everything needed for the Status Screen.
    """
    user_id = ensure_default_user(db)
    user = db.query(User).filter(User.id == user_id).first()
    stats = get_or_create_character_stats(db, user_id)

    # Get top 5 skills by XP
    top_skills = (
        db.query(Skill)
        .filter(Skill.user_id == user_id)
        .order_by(Skill.xp.desc())
        .limit(5)
        .all()
    )

    # Build skill summaries with progress info
    skill_summaries = []
    for skill in top_skills:
        progress = calculate_xp_progress(skill.xp, skill.level, is_skill=True)
        skill_summaries.append(SkillSummary(
            domain=skill.domain,
            name=skill.name,
            level=skill.level,
            xp=skill.xp,
            progress=progress,
        ))

    # Get achievement counts
    total_achievements = (
        db.query(func.count(Achievement.id))
        .filter(Achievement.user_id == user_id, Achievement.confirmed_at.isnot(None))
        .scalar()
    )

    # Get 5 most recent confirmed achievements
    recent = (
        db.query(Achievement)
        .filter(Achievement.user_id == user_id, Achievement.confirmed_at.isnot(None))
        .order_by(Achievement.confirmed_at.desc())
        .limit(5)
        .all()
    )
    recent_achievements = [
        {
            "id": str(a.id),
            "title": a.title,
            "xp_awarded": a.xp_awarded,
            "confirmed_at": a.confirmed_at.isoformat() if a.confirmed_at else None,
        }
        for a in recent
    ]

    # Calculate global progress
    global_progress = calculate_xp_progress(stats.global_xp, stats.global_level, is_skill=False)

    return CharacterStatusResponse(
        user_id=str(user_id),
        display_name=user.display_name,
        global_level=stats.global_level,
        global_xp=stats.global_xp,
        character_class=stats.character_class,
        subclass=stats.subclass,
        global_progress=global_progress,
        top_skills=skill_summaries,
        total_achievements=total_achievements or 0,
        recent_achievements=recent_achievements,
    )


# ---- Achievement Endpoints ----

@router.post("/achievements", response_model=AchievementResponse)
def create_achievement_endpoint(
    request: AchievementCreate,
    db: Session = Depends(get_db),
) -> dict:
    """Create a new manual achievement."""
    user_id = ensure_default_user(db)
    achievement = create_achievement(
        db=db,
        user_id=user_id,
        title=request.title,
        description=request.description,
        xp_awarded=request.xp_awarded,
        skill_domain=request.skill_domain,
        source="manual",
        auto_confirm=request.auto_confirm,
    )
    return AchievementResponse(
        id=str(achievement.id),
        title=achievement.title,
        description=achievement.description,
        xp_awarded=achievement.xp_awarded,
        skill_domain=achievement.skill_domain,
        source=achievement.source,
        confidence=achievement.confidence,
        confirmed_at=achievement.confirmed_at,
        created_at=achievement.created_at,
    )


@router.get("/achievements", response_model=list[AchievementResponse])
def list_achievements(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
) -> list:
    """
    List achievements. Filter by status: 'pending', 'confirmed', or all (default).
    """
    user_id = ensure_default_user(db)

    if status == "pending":
        achievements = get_pending_achievements(db, user_id)
    elif status == "confirmed":
        achievements = get_confirmed_achievements(db, user_id)
    else:
        achievements = (
            db.query(Achievement)
            .filter(Achievement.user_id == user_id)
            .order_by(Achievement.created_at.desc())
            .all()
        )

    return [
        AchievementResponse(
            id=str(a.id),
            title=a.title,
            description=a.description,
            xp_awarded=a.xp_awarded,
            skill_domain=a.skill_domain,
            source=a.source,
            confidence=a.confidence,
            confirmed_at=a.confirmed_at,
            created_at=a.created_at,
        )
        for a in achievements
    ]


@router.post("/achievements/{achievement_id}/confirm", response_model=AchievementConfirmResponse)
def confirm_achievement_endpoint(
    achievement_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """Confirm a pending achievement and award its XP."""
    user_id = ensure_default_user(db)
    result = confirm_achievement(db, uuid.UUID(achievement_id), user_id)
    if not result:
        raise HTTPException(status_code=404, detail="Achievement not found")
    if result.get("already_confirmed"):
        raise HTTPException(status_code=400, detail="Achievement already confirmed")
    return result


# ---- Questionnaire Endpoints ----

@router.get("/questionnaire/template/{response_type}")
def get_questionnaire(response_type: str) -> dict:
    """Get the questionnaire template for daily or weekly check-in."""
    template = get_questionnaire_template(response_type)
    if not template:
        raise HTTPException(status_code=404, detail="Invalid questionnaire type. Use 'daily' or 'weekly'.")
    return template


@router.post("/questionnaire/submit", response_model=QuestionnaireSubmitResponse)
def submit_questionnaire_endpoint(
    request: QuestionnaireSubmitRequest,
    db: Session = Depends(get_db),
) -> dict:
    """Submit a completed questionnaire and earn XP."""
    user_id = ensure_default_user(db)
    result = submit_questionnaire(
        db=db,
        user_id=user_id,
        response_type=request.response_type,
        responses=request.responses,
    )
    return result

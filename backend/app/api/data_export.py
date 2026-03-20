# LeveledLife Chronicle — Data Export API (P9-05)
# Version: v1.0.0
#
# Exports all user data as JSON for backup/portability.

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.character_stats import CharacterStats
from app.models.skill import Skill
from app.models.skill_tree import SkillTree
from app.models.journal_entry import JournalEntry
from app.models.achievement import Achievement
from app.models.questionnaire_response import QuestionnaireResponse
from app.models.narrative_entry import NarrativeEntry
from app.models.office_state import OfficeState

router = APIRouter(tags=["data"])


@router.get("/data/export")
def export_user_data(db: Session = Depends(get_db)) -> dict:
    """
    Export all data for the current user as a single JSON document.

    Includes: profile, stats, skills, skill trees, journal entries,
    achievements, questionnaire responses, narratives, and office state.
    """
    user_id = uuid.UUID(settings.default_user_id)

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "User not found"}

    stats = db.query(CharacterStats).filter(CharacterStats.user_id == user_id).first()
    skills = db.query(Skill).filter(Skill.user_id == user_id).all()
    trees = db.query(SkillTree).filter(SkillTree.user_id == user_id).all()
    entries = db.query(JournalEntry).filter(JournalEntry.user_id == user_id).all()
    achievements = db.query(Achievement).filter(Achievement.user_id == user_id).all()
    questionnaires = db.query(QuestionnaireResponse).filter(QuestionnaireResponse.user_id == user_id).all()
    narratives = db.query(NarrativeEntry).filter(NarrativeEntry.user_id == user_id).all()
    office = db.query(OfficeState).filter(OfficeState.user_id == user_id).first()

    return {
        "export_version": "1.0.0",
        "user": {
            "id": str(user.id),
            "display_name": user.display_name,
            "avatar_config": user.avatar_config,
            "created_at": user.created_at.isoformat(),
        },
        "character_stats": {
            "global_level": stats.global_level if stats else 1,
            "global_xp": stats.global_xp if stats else 0,
            "character_class": stats.character_class if stats else None,
            "subclass": stats.subclass if stats else None,
        } if stats else None,
        "skills": [
            {
                "domain": s.domain,
                "name": s.name,
                "level": s.level,
                "xp": s.xp,
                "tree_path": s.tree_path,
            }
            for s in skills
        ],
        "skill_trees": [
            {"domain": t.domain, "tree_data": t.tree_data}
            for t in trees
        ],
        "journal_entries": [
            {
                "transcript": e.transcript,
                "analysis": e.analysis,
                "created_at": e.created_at.isoformat(),
            }
            for e in entries
        ],
        "achievements": [
            {
                "title": a.title,
                "description": a.description,
                "xp_awarded": a.xp_awarded,
                "skill_domain": a.skill_domain,
                "source": a.source,
                "confirmed_at": a.confirmed_at.isoformat() if a.confirmed_at else None,
            }
            for a in achievements
        ],
        "questionnaire_responses": [
            {
                "response_type": q.response_type,
                "responses": q.responses,
                "xp_generated": q.xp_generated,
                "created_at": q.created_at.isoformat(),
            }
            for q in questionnaires
        ],
        "narratives": [
            {
                "content": n.content,
                "date_range_start": str(n.date_range_start),
                "date_range_end": str(n.date_range_end),
                "created_at": n.created_at.isoformat(),
            }
            for n in narratives
        ],
        "office_state": {
            "unlocked_items": office.unlocked_items if office else {},
            "room_config": office.room_config if office else {},
        },
    }

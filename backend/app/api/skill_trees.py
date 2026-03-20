# LeveledLife Chronicle — Skill Tree API Endpoints (P7-01, P7-02, P7-08)
# Version: v0.8.0

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.services.skill_tree_service import get_skill_trees, seed_skill_trees

router = APIRouter(prefix="/skill-trees", tags=["skill-trees"])


def get_default_user_id() -> uuid.UUID:
    return uuid.UUID(settings.default_user_id)


@router.get("")
def list_skill_trees(
    domain: Optional[str] = Query(None, description="Filter by domain"),
    db: Session = Depends(get_db),
) -> list[dict]:
    """
    Get all skill trees, optionally filtered by domain.
    Trees are auto-seeded on first access.
    """
    user_id = get_default_user_id()
    return get_skill_trees(db, user_id, domain)


@router.post("/seed")
def seed_trees(db: Session = Depends(get_db)) -> dict:
    """
    Seed all default skill trees for the user.
    Idempotent — won't duplicate existing trees.
    """
    user_id = get_default_user_id()
    created = seed_skill_trees(db, user_id)
    return {
        "seeded": len(created),
        "domains": [t.domain for t in created],
    }

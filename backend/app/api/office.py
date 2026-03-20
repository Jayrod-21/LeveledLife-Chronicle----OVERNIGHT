# LeveledLife Chronicle — Office API Endpoints (P6-04, P6-06, P6-07)
# Version: v0.7.0

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.services.office_service import get_office_status, check_and_unlock_items

router = APIRouter(prefix="/office", tags=["office"])


def get_default_user_id() -> uuid.UUID:
    return uuid.UUID(settings.default_user_id)


@router.get("/status")
def get_office(db: Session = Depends(get_db)) -> dict:
    """Get the full office status with all items and their lock state."""
    user_id = get_default_user_id()
    return get_office_status(db, user_id)


@router.post("/check-unlocks")
def check_unlocks(db: Session = Depends(get_db)) -> dict:
    """
    Check for newly unlockable office items based on current stats.
    Returns any items that were just unlocked.
    """
    user_id = get_default_user_id()
    newly_unlocked = check_and_unlock_items(db, user_id)
    return {
        "newly_unlocked": [
            {
                "item_id": u["item"]["id"],
                "item_name": u["item"]["name"],
                "trigger": u["unlock_info"]["trigger"],
            }
            for u in newly_unlocked
        ],
        "count": len(newly_unlocked),
    }

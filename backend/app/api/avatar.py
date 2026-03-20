# LeveledLife Chronicle — Avatar API Endpoints (P5-06, P5-07, P5-08)
# Version: v0.6.0

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.services.avatar_service import get_avatar_config, update_avatar_customization

router = APIRouter(prefix="/avatar", tags=["avatar"])


def get_default_user_id() -> uuid.UUID:
    return uuid.UUID(settings.default_user_id)


@router.get("/config")
def get_avatar(db: Session = Depends(get_db)) -> dict:
    """Get the current avatar layer configuration."""
    user_id = get_default_user_id()
    return get_avatar_config(db, user_id)


@router.put("/customize")
def customize_avatar(customization: dict, db: Session = Depends(get_db)) -> dict:
    """
    Update avatar customization choices.

    Body example:
    {
        "skin_tone": "light",
        "hair_style": "short",
        "hair_color": "brown",
        "gender_expression": "masculine"
    }
    """
    user_id = get_default_user_id()
    return update_avatar_customization(db, user_id, customization)

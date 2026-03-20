# LeveledLife Chronicle — Office Service (P6-02, P6-03, P6-06)
# Version: v0.7.0
#
# Manages the interactive office environment — tracking unlocked items,
# checking unlock conditions, and persisting office state.

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.office_state import OfficeState
from app.models.skill import Skill
from app.models.character_stats import CharacterStats


# ---- Office Item Definitions (P6-02, P6-03) ----
# Each item has unlock conditions based on skill levels or global level.
OFFICE_ITEMS = [
    {
        "id": "desk",
        "name": "Basic Desk",
        "description": "A simple workspace. Always present.",
        "unlock_type": "always",
        "unlock_condition": None,
        "position": {"x": 50, "y": 60},
        "linked_domain": None,
    },
    {
        "id": "bookshelf",
        "name": "Bookshelf",
        "description": "A tall bookshelf filled with knowledge. Unlocked by Learning skills.",
        "unlock_type": "skill_domain_level",
        "unlock_condition": {"domain": "Learning", "min_level": 5},
        "position": {"x": 10, "y": 30},
        "linked_domain": "Learning",
    },
    {
        "id": "whiteboard",
        "name": "Strategy Whiteboard",
        "description": "A whiteboard for planning and strategy visualization.",
        "unlock_type": "skill_domain_level",
        "unlock_condition": {"domain": "Strategy", "min_level": 3},
        "position": {"x": 80, "y": 25},
        "linked_domain": "Strategy",
    },
    {
        "id": "gym_corner",
        "name": "Gym Corner",
        "description": "Exercise equipment for the dedicated athlete.",
        "unlock_type": "skill_domain_level",
        "unlock_condition": {"domain": "Fitness", "min_level": 5},
        "position": {"x": 85, "y": 65},
        "linked_domain": "Fitness",
    },
    {
        "id": "workstation",
        "name": "Pro Workstation",
        "description": "Dual-monitor setup with mechanical keyboard.",
        "unlock_type": "skill_domain_level",
        "unlock_condition": {"domain": "Technical", "min_level": 8},
        "position": {"x": 45, "y": 50},
        "linked_domain": "Technical",
    },
    {
        "id": "art_corner",
        "name": "Art Corner",
        "description": "An easel and supplies for creative expression.",
        "unlock_type": "skill_domain_level",
        "unlock_condition": {"domain": "Creative", "min_level": 5},
        "position": {"x": 15, "y": 65},
        "linked_domain": "Creative",
    },
    {
        "id": "trophy_shelf",
        "name": "Trophy Shelf",
        "description": "A display for achievements and milestones.",
        "unlock_type": "global_level",
        "unlock_condition": {"min_level": 10},
        "position": {"x": 50, "y": 20},
        "linked_domain": None,
    },
    {
        "id": "financial_desk",
        "name": "Financial Desk",
        "description": "Bloomberg terminal aesthetic. Money management station.",
        "unlock_type": "skill_domain_level",
        "unlock_condition": {"domain": "Finance", "min_level": 5},
        "position": {"x": 70, "y": 50},
        "linked_domain": "Finance",
    },
    {
        "id": "meditation_corner",
        "name": "Meditation Corner",
        "description": "A zen space for reflection. Unlocked at level 15.",
        "unlock_type": "global_level",
        "unlock_condition": {"min_level": 15},
        "position": {"x": 20, "y": 45},
        "linked_domain": None,
    },
    {
        "id": "premium_desk",
        "name": "Executive Desk",
        "description": "A massive mahogany desk. Symbol of mastery.",
        "unlock_type": "global_level",
        "unlock_condition": {"min_level": 30},
        "position": {"x": 50, "y": 55},
        "linked_domain": None,
    },
]


def get_or_create_office_state(db: Session, user_id: uuid.UUID) -> OfficeState:
    """
    Get the user's office state, creating a default one if it doesn't exist.

    Args:
        db: Database session.
        user_id: The user's UUID.

    Returns:
        The user's OfficeState row.
    """
    state = db.query(OfficeState).filter(OfficeState.user_id == user_id).first()
    if not state:
        state = OfficeState(
            user_id=user_id,
            unlocked_items={"desk": {"unlocked_at": datetime.utcnow().isoformat(), "trigger": "Default"}},
            room_config={"theme": "default", "layout": "standard"},
        )
        db.add(state)
        db.commit()
        db.refresh(state)
    return state


def check_and_unlock_items(db: Session, user_id: uuid.UUID) -> list[dict]:
    """
    Check all office items against the user's current stats and unlock
    any items whose conditions are now met.

    Args:
        db: Database session.
        user_id: The user's UUID.

    Returns:
        List of newly unlocked item dicts (empty if nothing new unlocked).
    """
    state = get_or_create_office_state(db, user_id)
    stats = db.query(CharacterStats).filter(CharacterStats.user_id == user_id).first()

    # Get max skill level per domain
    domain_levels = dict(
        db.query(Skill.domain, func.max(Skill.level))
        .filter(Skill.user_id == user_id)
        .group_by(Skill.domain)
        .all()
    )

    newly_unlocked = []
    unlocked = dict(state.unlocked_items)  # Make a mutable copy

    for item in OFFICE_ITEMS:
        item_id = item["id"]

        # Skip if already unlocked
        if item_id in unlocked:
            continue

        # Check unlock conditions
        should_unlock = False

        if item["unlock_type"] == "always":
            should_unlock = True

        elif item["unlock_type"] == "global_level" and stats:
            min_level = item["unlock_condition"]["min_level"]
            if stats.global_level >= min_level:
                should_unlock = True

        elif item["unlock_type"] == "skill_domain_level":
            domain = item["unlock_condition"]["domain"]
            min_level = item["unlock_condition"]["min_level"]
            if domain_levels.get(domain, 0) >= min_level:
                should_unlock = True

        if should_unlock:
            unlock_info = {
                "unlocked_at": datetime.utcnow().isoformat(),
                "trigger": _get_unlock_trigger_text(item),
            }
            unlocked[item_id] = unlock_info
            newly_unlocked.append({
                "item": item,
                "unlock_info": unlock_info,
            })

    # Persist if anything new was unlocked
    if newly_unlocked:
        state.unlocked_items = unlocked
        state.updated_at = datetime.utcnow()
        db.commit()

    return newly_unlocked


def get_office_status(db: Session, user_id: uuid.UUID) -> dict:
    """
    Get the full office status including all items and their lock state.

    Returns:
        Dict with all items and whether each is unlocked or locked.
    """
    state = get_or_create_office_state(db, user_id)
    unlocked = state.unlocked_items or {}

    items_status = []
    for item in OFFICE_ITEMS:
        item_id = item["id"]
        is_unlocked = item_id in unlocked
        items_status.append({
            **item,
            "unlocked": is_unlocked,
            "unlock_info": unlocked.get(item_id),
        })

    return {
        "room_config": state.room_config,
        "items": items_status,
        "total_items": len(OFFICE_ITEMS),
        "unlocked_count": len(unlocked),
    }


def _get_unlock_trigger_text(item: dict) -> str:
    """Generate human-readable unlock trigger text."""
    if item["unlock_type"] == "always":
        return "Default item"
    elif item["unlock_type"] == "global_level":
        return f"Reached Level {item['unlock_condition']['min_level']}"
    elif item["unlock_type"] == "skill_domain_level":
        return f"{item['unlock_condition']['domain']} skill reached Level {item['unlock_condition']['min_level']}"
    return "Unknown trigger"

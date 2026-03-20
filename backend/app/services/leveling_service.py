# LeveledLife Chronicle — Leveling Service (P2-03, P2-06)
# Version: v0.3.0
#
# Handles XP logging, level-up detection, and stat updates.
# This is the core "game loop" — when XP is gained, this service
# checks for level-ups and triggers class recalculation.

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.user import User
from app.models.character_stats import CharacterStats
from app.models.skill import Skill
from app.services.xp_service import calculate_level_from_xp, calculate_xp_progress
from app.services.class_service import calculate_class, calculate_subclass


def get_or_create_character_stats(db: Session, user_id: uuid.UUID) -> CharacterStats:
    """
    Get existing character stats for a user, or create default stats.

    Every user needs a character_stats row. This function ensures one exists,
    creating it with default values (level 1, 0 XP) if not found.

    Args:
        db: Database session.
        user_id: The user's UUID.

    Returns:
        The user's CharacterStats row.
    """
    stats = db.query(CharacterStats).filter(CharacterStats.user_id == user_id).first()
    if not stats:
        # Create default stats for a new player
        stats = CharacterStats(
            user_id=user_id,
            global_level=1,
            global_xp=0,
            character_class=None,
            subclass=None,
        )
        db.add(stats)
        db.commit()
        db.refresh(stats)
    return stats


def log_xp(
    db: Session,
    user_id: uuid.UUID,
    xp_amount: int,
    skill_domain: Optional[str] = None,
    skill_name: Optional[str] = None,
    source: str = "manual",
) -> dict:
    """
    Log XP for a user, updating both global and skill-specific stats.

    This is the main XP entry point. It:
    1. Adds XP to the global character stats
    2. Checks for global level-up
    3. If a skill is specified, adds XP to that skill and checks for skill level-up
    4. Recalculates class assignment based on new XP distribution

    Args:
        db: Database session.
        user_id: The user's UUID.
        xp_amount: How much XP to award (must be positive).
        skill_domain: Optional skill domain (e.g., "Technical").
        skill_name: Optional specific skill name (e.g., "Python Programming").
        source: Where this XP came from ("manual", "journal", "questionnaire").

    Returns:
        Dict with updated stats, level-up info, and class changes.
    """
    result = {
        "xp_awarded": xp_amount,
        "source": source,
        "global_level_up": False,
        "skill_level_up": False,
        "class_changed": False,
        "old_global_level": None,
        "new_global_level": None,
        "old_skill_level": None,
        "new_skill_level": None,
        "old_class": None,
        "new_class": None,
    }

    # ---- Step 1: Update global XP ----
    stats = get_or_create_character_stats(db, user_id)
    old_global_level = stats.global_level
    result["old_global_level"] = old_global_level
    result["old_class"] = stats.character_class

    # Add XP to global total
    stats.global_xp += xp_amount

    # Check if the user leveled up globally
    new_global_level = calculate_level_from_xp(stats.global_xp, is_skill=False)
    if new_global_level > old_global_level:
        stats.global_level = new_global_level
        result["global_level_up"] = True
    result["new_global_level"] = new_global_level

    # ---- Step 2: Update skill XP (if a skill was specified) ----
    if skill_domain and skill_name:
        # Find or create the skill
        skill = db.query(Skill).filter(
            Skill.user_id == user_id,
            Skill.domain == skill_domain,
            Skill.name == skill_name,
        ).first()

        if not skill:
            # Create a new skill entry for this user
            skill = Skill(
                user_id=user_id,
                domain=skill_domain,
                name=skill_name,
                level=1,
                xp=0,
                tree_path=f"{skill_domain}/{skill_name}",
            )
            db.add(skill)

        old_skill_level = skill.level
        result["old_skill_level"] = old_skill_level

        # Add XP to the skill
        skill.xp += xp_amount

        # Check for skill level-up
        new_skill_level = calculate_level_from_xp(skill.xp, is_skill=True)
        if new_skill_level > old_skill_level:
            skill.level = new_skill_level
            result["skill_level_up"] = True
        result["new_skill_level"] = new_skill_level
        result["skill_domain"] = skill_domain
        result["skill_name"] = skill_name

    # ---- Step 3: Recalculate class ----
    # Get XP totals by domain for class calculation
    domain_xp = (
        db.query(Skill.domain, func.sum(Skill.xp))
        .filter(Skill.user_id == user_id)
        .group_by(Skill.domain)
        .all()
    )
    skill_xp_by_domain = {domain: int(xp) for domain, xp in domain_xp}

    new_class = calculate_class(skill_xp_by_domain)
    if new_class and new_class != stats.character_class:
        stats.character_class = new_class
        result["class_changed"] = True
    result["new_class"] = new_class or stats.character_class

    # ---- Step 4: Check for subclass ----
    if skill_domain:
        tree_xp = (
            db.query(Skill.name, Skill.xp)
            .filter(Skill.user_id == user_id, Skill.domain == skill_domain)
            .all()
        )
        skill_xp_by_tree = {name: int(xp) for name, xp in tree_xp}
        subclass = calculate_subclass(skill_xp_by_tree, skill_domain)
        if subclass and subclass != stats.subclass:
            stats.subclass = subclass
            result["subclass"] = subclass

    # Update timestamp and commit
    stats.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(stats)

    # Add current progress info to the result
    result["global_progress"] = calculate_xp_progress(
        stats.global_xp, stats.global_level, is_skill=False
    )

    return result

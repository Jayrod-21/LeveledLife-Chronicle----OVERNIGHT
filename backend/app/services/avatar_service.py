# LeveledLife Chronicle — Avatar Service (P5-01, P5-03, P5-04, P5-05)
# Version: v0.6.0
#
# Manages the SVG layered avatar system. Determines which avatar layers
# to display based on the user's level, class, and skill progression.

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.models.user import User
from app.models.character_stats import CharacterStats
from app.models.skill import Skill


# ---- SVG Layer Architecture (P5-01) ----
# The avatar is composed of stacked SVG layers that can be swapped
# independently based on user stats. This allows the avatar to
# evolve visually without regenerating the entire image.

AVATAR_LAYERS = [
    "base_body",      # Body shape and skin tone
    "physique",        # Body definition (from Fitness skill)
    "outfit",          # Clothing (from class and level)
    "accessory",       # Accessories (from achievements/level)
    "class_marker",    # Class-specific visual identifier (aura, emblem)
]

# ---- Class → Outfit Mapping (P5-05) ----
# Each class has themed outfit sets that unlock at level thresholds.
CLASS_OUTFITS = {
    "Sovereign": {
        "tiers": [
            {"min_level": 1, "outfit": "sovereign_basic", "label": "Business Casual"},
            {"min_level": 10, "outfit": "sovereign_mid", "label": "Executive Suit"},
            {"min_level": 25, "outfit": "sovereign_elite", "label": "Imperial Regalia"},
            {"min_level": 50, "outfit": "sovereign_legend", "label": "Sovereign's Mantle"},
        ],
    },
    "Architect": {
        "tiers": [
            {"min_level": 1, "outfit": "architect_basic", "label": "Techwear Starter"},
            {"min_level": 10, "outfit": "architect_mid", "label": "Builder's Coat"},
            {"min_level": 25, "outfit": "architect_elite", "label": "Master Architect"},
            {"min_level": 50, "outfit": "architect_legend", "label": "Grand Architect"},
        ],
    },
    "Scholar": {
        "tiers": [
            {"min_level": 1, "outfit": "scholar_basic", "label": "Student Robe"},
            {"min_level": 10, "outfit": "scholar_mid", "label": "Academic Vestment"},
            {"min_level": 25, "outfit": "scholar_elite", "label": "Sage's Attire"},
            {"min_level": 50, "outfit": "scholar_legend", "label": "Grand Scholar"},
        ],
    },
    "Vanguard": {
        "tiers": [
            {"min_level": 1, "outfit": "vanguard_basic", "label": "Training Gear"},
            {"min_level": 10, "outfit": "vanguard_mid", "label": "Combat Suit"},
            {"min_level": 25, "outfit": "vanguard_elite", "label": "Elite Armor"},
            {"min_level": 50, "outfit": "vanguard_legend", "label": "Champion's Plate"},
        ],
    },
    "Phantom": {
        "tiers": [
            {"min_level": 1, "outfit": "phantom_basic", "label": "Shadow Suit"},
            {"min_level": 10, "outfit": "phantom_mid", "label": "Stealth Coat"},
            {"min_level": 25, "outfit": "phantom_elite", "label": "Phantom Cloak"},
            {"min_level": 50, "outfit": "phantom_legend", "label": "Phantom's Veil"},
        ],
    },
    "Artisan": {
        "tiers": [
            {"min_level": 1, "outfit": "artisan_basic", "label": "Creative Apron"},
            {"min_level": 10, "outfit": "artisan_mid", "label": "Master's Smock"},
            {"min_level": 25, "outfit": "artisan_elite", "label": "Artisan's Garb"},
            {"min_level": 50, "outfit": "artisan_legend", "label": "Grand Artisan"},
        ],
    },
}

# ---- Physique Progression (P5-04) ----
# Fitness skill level maps to body physique variants
PHYSIQUE_TIERS = [
    {"min_fitness_level": 1, "physique": "default", "label": "Standard"},
    {"min_fitness_level": 5, "physique": "toned", "label": "Toned"},
    {"min_fitness_level": 15, "physique": "athletic", "label": "Athletic"},
    {"min_fitness_level": 30, "physique": "muscular", "label": "Muscular"},
    {"min_fitness_level": 50, "physique": "peak", "label": "Peak Form"},
]


def get_avatar_config(db: Session, user_id: uuid.UUID) -> dict:
    """
    Determine the complete avatar configuration based on user stats.

    Calculates which SVG layers to display by checking:
    - User's customization choices (skin tone, hair, etc.)
    - Current class → outfit tier
    - Fitness skill level → physique tier
    - Global level → accessory tier
    - Class → class marker variant

    Args:
        db: Database session.
        user_id: The user's UUID.

    Returns:
        Dict containing all layer definitions and their active variants.
    """
    # Get user data
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return _default_avatar_config()

    stats = db.query(CharacterStats).filter(CharacterStats.user_id == user_id).first()
    if not stats:
        return _default_avatar_config()

    # Get the user's customization choices
    custom = user.avatar_config or {}

    # ---- Determine outfit based on class and level ----
    outfit = _get_outfit_for_level(stats.character_class, stats.global_level)

    # ---- Determine physique based on Fitness skill ----
    fitness_skill = (
        db.query(Skill)
        .filter(Skill.user_id == user_id, Skill.domain == "Fitness")
        .order_by(Skill.level.desc())
        .first()
    )
    fitness_level = fitness_skill.level if fitness_skill else 1
    physique = _get_physique_for_level(fitness_level)

    # ---- Determine accessories based on global level ----
    accessories = []
    if stats.global_level >= 5:
        accessories.append("basic_aura")
    if stats.global_level >= 15:
        accessories.append("level_badge")
    if stats.global_level >= 30:
        accessories.append("power_glow")
    if stats.global_level >= 50:
        accessories.append("legendary_effects")

    # ---- Class marker ----
    class_marker = f"{(stats.character_class or 'none').lower()}_emblem"

    return {
        "layers": AVATAR_LAYERS,
        "active_config": {
            "base_body": {
                "skin_tone": custom.get("skin_tone", "medium"),
                "hair_style": custom.get("hair_style", "default"),
                "hair_color": custom.get("hair_color", "dark"),
                "gender_expression": custom.get("gender_expression", "neutral"),
            },
            "physique": physique,
            "outfit": outfit,
            "accessory": accessories,
            "class_marker": class_marker,
        },
        "character_class": stats.character_class,
        "global_level": stats.global_level,
        "fitness_level": fitness_level,
    }


def update_avatar_customization(
    db: Session,
    user_id: uuid.UUID,
    customization: dict,
) -> dict:
    """
    Update the user's avatar customization choices.

    Args:
        db: Database session.
        user_id: The user's UUID.
        customization: Dict with keys like skin_tone, hair_style, etc.

    Returns:
        Updated avatar config.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {}

    # Merge with existing config
    current = user.avatar_config or {}
    current.update(customization)
    user.avatar_config = current
    db.commit()

    return get_avatar_config(db, user_id)


def _get_outfit_for_level(character_class: Optional[str], level: int) -> dict:
    """Determine which outfit tier is active for the given class and level."""
    if not character_class or character_class not in CLASS_OUTFITS:
        return {"id": "default_basic", "label": "Default Outfit"}

    tiers = CLASS_OUTFITS[character_class]["tiers"]
    active = tiers[0]  # Start with the lowest tier
    for tier in tiers:
        if level >= tier["min_level"]:
            active = tier
    return {"id": active["outfit"], "label": active["label"]}


def _get_physique_for_level(fitness_level: int) -> dict:
    """Determine which physique variant is active for the given Fitness level."""
    active = PHYSIQUE_TIERS[0]
    for tier in PHYSIQUE_TIERS:
        if fitness_level >= tier["min_fitness_level"]:
            active = tier
    return {"id": active["physique"], "label": active["label"]}


def _default_avatar_config() -> dict:
    """Return default avatar config for users with no data."""
    return {
        "layers": AVATAR_LAYERS,
        "active_config": {
            "base_body": {
                "skin_tone": "medium",
                "hair_style": "default",
                "hair_color": "dark",
                "gender_expression": "neutral",
            },
            "physique": {"id": "default", "label": "Standard"},
            "outfit": {"id": "default_basic", "label": "Default Outfit"},
            "accessory": [],
            "class_marker": "none_emblem",
        },
        "character_class": None,
        "global_level": 1,
        "fitness_level": 1,
    }

# LeveledLife Chronicle — XP Calculation Service (P2-01, P2-02)
# Version: v0.3.0
#
# Contains all XP formula calculations for global and skill leveling.
# These formulas define the "grind curve" — how much XP is needed
# to reach each level. Higher levels require exponentially more XP.

import math


def calculate_global_xp_threshold(level: int) -> int:
    """
    Calculate the total XP required to reach a given global character level.

    Formula: XP_required = 100 * (level ^ 1.8)

    This creates a steep but manageable curve:
    - Level 2:  349 XP
    - Level 5:  1,638 XP
    - Level 10: 6,310 XP
    - Level 20: 22,000 XP
    - Level 50: 115,478 XP

    Args:
        level: The target level (must be >= 1).

    Returns:
        The total XP required to reach that level (integer).
    """
    if level <= 1:
        return 0  # Level 1 requires no XP — it's the starting level
    return int(100 * math.pow(level, 1.8))


def calculate_skill_xp_threshold(skill_level: int) -> int:
    """
    Calculate the total XP required to reach a given skill level.

    Formula: XP_required = 50 * (skill_level ^ 2.0)

    Steeper than global XP — individual skills are harder to level:
    - Level 2:  200 XP
    - Level 5:  1,250 XP
    - Level 10: 5,000 XP
    - Level 20: 20,000 XP
    - Level 50: 125,000 XP

    Args:
        skill_level: The target skill level (must be >= 1).

    Returns:
        The total XP required to reach that skill level (integer).
    """
    if skill_level <= 1:
        return 0  # Level 1 requires no XP
    return int(50 * math.pow(skill_level, 2.0))


def calculate_level_from_xp(xp: int, is_skill: bool = False) -> int:
    """
    Determine the current level based on total accumulated XP.

    Works by iterating through levels until the XP threshold exceeds
    the given XP amount. Returns the highest level the user qualifies for.

    Args:
        xp: Total accumulated XP.
        is_skill: If True, use skill XP curve; if False, use global curve.

    Returns:
        The current level (integer, minimum 1).
    """
    # Pick the right formula based on whether this is a skill or global
    threshold_fn = calculate_skill_xp_threshold if is_skill else calculate_global_xp_threshold

    level = 1
    # Keep incrementing until the next level requires more XP than we have
    while threshold_fn(level + 1) <= xp:
        level += 1
    return level


def calculate_xp_progress(xp: int, current_level: int, is_skill: bool = False) -> dict:
    """
    Calculate XP progress within the current level.

    Returns info useful for displaying an XP progress bar:
    - How much XP into the current level the user is
    - How much total XP is needed for the next level
    - Percentage progress toward the next level

    Args:
        xp: Total accumulated XP.
        current_level: The user's current level.
        is_skill: If True, use skill curve; if False, use global curve.

    Returns:
        Dict with current_xp, xp_for_next_level, xp_in_level, progress_percent.
    """
    threshold_fn = calculate_skill_xp_threshold if is_skill else calculate_global_xp_threshold

    # XP threshold for the current level and the next level
    current_threshold = threshold_fn(current_level)
    next_threshold = threshold_fn(current_level + 1)

    # How much XP the user has earned within this level bracket
    xp_in_level = xp - current_threshold
    # Total XP needed to go from current level to next level
    xp_needed = next_threshold - current_threshold

    # Calculate percentage (avoid division by zero)
    progress_percent = (xp_in_level / xp_needed * 100) if xp_needed > 0 else 0.0

    return {
        "current_xp": xp,
        "current_level": current_level,
        "xp_for_current_level": current_threshold,
        "xp_for_next_level": next_threshold,
        "xp_in_level": xp_in_level,
        "xp_needed_for_next": xp_needed,
        "progress_percent": round(progress_percent, 2),
    }

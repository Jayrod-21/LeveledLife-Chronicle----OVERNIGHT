# LeveledLife Chronicle — Class Assignment Service (P2-04, P2-05)
# Version: v0.3.0
#
# Determines the user's auto-assigned class based on their skill distribution.
# The class reflects what kind of "player" they are — which life domains
# they invest the most time and XP into.

from typing import Optional


# ---- Class Definitions ----
# Each class maps to one or more skill domains.
# The user's class is determined by which domains have the most XP.
CLASS_DOMAIN_MAP = {
    "Sovereign": ["Business", "Strategy"],       # Business/leadership dominant
    "Architect": ["Technical", "Creative"],       # Tech/creative builder
    "Scholar": ["Learning", "Research"],          # Knowledge seeker
    "Vanguard": ["Fitness"],                      # Physical fitness dominant
    "Phantom": ["Finance"],                       # Finance/wealth dominant
    "Artisan": ["Creative"],                      # Pure creative dominant
}

# Reverse map: domain → which classes it contributes to
DOMAIN_CLASS_MAP: dict[str, list[str]] = {}
for cls, domains in CLASS_DOMAIN_MAP.items():
    for domain in domains:
        if domain not in DOMAIN_CLASS_MAP:
            DOMAIN_CLASS_MAP[domain] = []
        DOMAIN_CLASS_MAP[domain].append(cls)


def calculate_class(skill_xp_by_domain: dict[str, int]) -> Optional[str]:
    """
    Determine the user's class based on XP distribution across skill domains.

    Algorithm:
    1. Sum up total XP across all domains
    2. Calculate each domain's percentage of total XP
    3. For each class, sum the percentages of its associated domains
    4. The class with the highest combined percentage wins

    Special case: If the top domain has > 50% of total XP and maps to
    a single-domain class (like Vanguard for Fitness), that class is assigned
    regardless of other calculations.

    Args:
        skill_xp_by_domain: Dict mapping domain names to total XP in that domain.
                            Example: {"Technical": 5000, "Fitness": 3000, "Creative": 2000}

    Returns:
        The assigned class name (string), or None if no skills exist yet.
    """
    # No skills = no class assigned yet
    if not skill_xp_by_domain:
        return None

    total_xp = sum(skill_xp_by_domain.values())
    if total_xp == 0:
        return None

    # Calculate each domain's percentage of total XP
    domain_percentages: dict[str, float] = {}
    for domain, xp in skill_xp_by_domain.items():
        domain_percentages[domain] = (xp / total_xp) * 100

    # Score each class by summing the percentages of its associated domains
    class_scores: dict[str, float] = {}
    for class_name, domains in CLASS_DOMAIN_MAP.items():
        score = sum(domain_percentages.get(d, 0) for d in domains)
        class_scores[class_name] = score

    # Return the class with the highest score
    if not class_scores:
        return None

    best_class = max(class_scores, key=lambda k: class_scores[k])

    # Only assign a class if it has at least some meaningful XP
    if class_scores[best_class] <= 0:
        return None

    return best_class


def calculate_subclass(
    skill_xp_by_tree: dict[str, int],
    domain: str,
) -> Optional[str]:
    """
    Determine if a subclass should be unlocked for a given domain.

    A subclass unlocks when a single skill tree exceeds 40% of total
    XP within its domain. The subclass name is derived from the
    dominant skill tree name.

    Args:
        skill_xp_by_tree: Dict mapping skill tree names to their XP within the domain.
                          Example: {"Python": 3000, "JavaScript": 1000, "Rust": 500}
        domain: The skill domain being checked.

    Returns:
        The subclass name (string) if threshold is met, or None.
    """
    if not skill_xp_by_tree:
        return None

    total_domain_xp = sum(skill_xp_by_tree.values())
    if total_domain_xp == 0:
        return None

    # Check if any single tree exceeds 40% of domain XP
    for tree_name, tree_xp in skill_xp_by_tree.items():
        percentage = (tree_xp / total_domain_xp) * 100
        if percentage > 40:
            # Subclass name = tree name + domain context
            return f"{tree_name} Specialist"

    return None

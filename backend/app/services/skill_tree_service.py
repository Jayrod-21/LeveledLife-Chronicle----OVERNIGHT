# LeveledLife Chronicle — Skill Tree Service (P7-01, P7-02, P7-03, P7-05)
# Version: v0.8.0
#
# Manages skill tree data structures, seeding initial trees,
# and node unlock/progression logic.

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.skill_tree import SkillTree
from app.models.skill import Skill


# ---- Initial Skill Tree Seeds (P7-02, P7-03) ----
# These define the default skill tree structures for each domain.
# Each tree is a JSONB blob with nodes and edges.

SEED_TREES = {
    "Business": {
        "domain": "Business",
        "nodes": [
            {"id": "biz_root", "name": "Business Fundamentals", "parent": None, "xp_required": 0, "level": 0},
            {"id": "biz_strategy", "name": "Strategy", "parent": "biz_root", "xp_required": 100, "level": 1},
            {"id": "biz_leadership", "name": "Leadership", "parent": "biz_root", "xp_required": 100, "level": 1},
            {"id": "biz_marketing", "name": "Marketing", "parent": "biz_root", "xp_required": 100, "level": 1},
            {"id": "biz_negotiation", "name": "Negotiation", "parent": "biz_strategy", "xp_required": 250, "level": 2},
            {"id": "biz_ops", "name": "Operations", "parent": "biz_strategy", "xp_required": 250, "level": 2},
            {"id": "biz_team_mgmt", "name": "Team Management", "parent": "biz_leadership", "xp_required": 250, "level": 2},
        ],
    },
    "Technical": {
        "domain": "Technical",
        "nodes": [
            {"id": "tech_root", "name": "Technical Foundations", "parent": None, "xp_required": 0, "level": 0},
            {"id": "tech_coding", "name": "Programming", "parent": "tech_root", "xp_required": 100, "level": 1},
            {"id": "tech_data", "name": "Data Analysis", "parent": "tech_root", "xp_required": 100, "level": 1},
            {"id": "tech_systems", "name": "Systems Design", "parent": "tech_root", "xp_required": 100, "level": 1},
            {"id": "tech_python", "name": "Python", "parent": "tech_coding", "xp_required": 200, "level": 2},
            {"id": "tech_js", "name": "JavaScript", "parent": "tech_coding", "xp_required": 200, "level": 2},
            {"id": "tech_stats", "name": "Statistical Modeling", "parent": "tech_data", "xp_required": 300, "level": 2},
            {"id": "tech_bayesian", "name": "Bayesian Methods", "parent": "tech_stats", "xp_required": 500, "level": 3},
            {"id": "tech_applied_bayes", "name": "Applied Bayesian", "parent": "tech_bayesian", "xp_required": 800, "level": 4},
            {"id": "tech_ml", "name": "Machine Learning", "parent": "tech_data", "xp_required": 400, "level": 2},
        ],
    },
    "Creative": {
        "domain": "Creative",
        "nodes": [
            {"id": "cre_root", "name": "Creative Foundations", "parent": None, "xp_required": 0, "level": 0},
            {"id": "cre_writing", "name": "Writing", "parent": "cre_root", "xp_required": 100, "level": 1},
            {"id": "cre_design", "name": "Design", "parent": "cre_root", "xp_required": 100, "level": 1},
            {"id": "cre_music", "name": "Music", "parent": "cre_root", "xp_required": 100, "level": 1},
            {"id": "cre_copywriting", "name": "Copywriting", "parent": "cre_writing", "xp_required": 250, "level": 2},
            {"id": "cre_storytelling", "name": "Storytelling", "parent": "cre_writing", "xp_required": 250, "level": 2},
            {"id": "cre_ui_design", "name": "UI Design", "parent": "cre_design", "xp_required": 300, "level": 2},
        ],
    },
    "Fitness": {
        "domain": "Fitness",
        "nodes": [
            {"id": "fit_root", "name": "Fitness Foundations", "parent": None, "xp_required": 0, "level": 0},
            {"id": "fit_strength", "name": "Strength Training", "parent": "fit_root", "xp_required": 100, "level": 1},
            {"id": "fit_cardio", "name": "Cardio", "parent": "fit_root", "xp_required": 100, "level": 1},
            {"id": "fit_flexibility", "name": "Flexibility", "parent": "fit_root", "xp_required": 100, "level": 1},
            {"id": "fit_nutrition", "name": "Nutrition", "parent": "fit_root", "xp_required": 100, "level": 1},
            {"id": "fit_powerlifting", "name": "Powerlifting", "parent": "fit_strength", "xp_required": 300, "level": 2},
            {"id": "fit_running", "name": "Running", "parent": "fit_cardio", "xp_required": 250, "level": 2},
        ],
    },
    "Finance": {
        "domain": "Finance",
        "nodes": [
            {"id": "fin_root", "name": "Financial Foundations", "parent": None, "xp_required": 0, "level": 0},
            {"id": "fin_budgeting", "name": "Budgeting", "parent": "fin_root", "xp_required": 100, "level": 1},
            {"id": "fin_investing", "name": "Investing", "parent": "fin_root", "xp_required": 100, "level": 1},
            {"id": "fin_tax", "name": "Tax Strategy", "parent": "fin_root", "xp_required": 100, "level": 1},
            {"id": "fin_stocks", "name": "Stock Analysis", "parent": "fin_investing", "xp_required": 300, "level": 2},
            {"id": "fin_real_estate", "name": "Real Estate", "parent": "fin_investing", "xp_required": 300, "level": 2},
        ],
    },
    "Learning": {
        "domain": "Learning",
        "nodes": [
            {"id": "learn_root", "name": "Learning Foundations", "parent": None, "xp_required": 0, "level": 0},
            {"id": "learn_reading", "name": "Reading", "parent": "learn_root", "xp_required": 100, "level": 1},
            {"id": "learn_research", "name": "Research Methods", "parent": "learn_root", "xp_required": 100, "level": 1},
            {"id": "learn_courses", "name": "Online Courses", "parent": "learn_root", "xp_required": 100, "level": 1},
            {"id": "learn_speed_read", "name": "Speed Reading", "parent": "learn_reading", "xp_required": 250, "level": 2},
            {"id": "learn_note_taking", "name": "Note-Taking Systems", "parent": "learn_reading", "xp_required": 200, "level": 2},
            {"id": "learn_academic", "name": "Academic Research", "parent": "learn_research", "xp_required": 300, "level": 2},
        ],
    },
}


def seed_skill_trees(db: Session, user_id: uuid.UUID) -> list[SkillTree]:
    """
    Create default skill trees for a new user.

    Only creates trees that don't already exist for the user.

    Args:
        db: Database session.
        user_id: The user's UUID.

    Returns:
        List of created SkillTree objects.
    """
    created = []
    existing_domains = set(
        d[0] for d in
        db.query(SkillTree.domain)
        .filter(SkillTree.user_id == user_id)
        .all()
    )

    for domain, tree_data in SEED_TREES.items():
        if domain not in existing_domains:
            tree = SkillTree(
                user_id=user_id,
                domain=domain,
                tree_data=tree_data,
            )
            db.add(tree)
            created.append(tree)

    if created:
        db.commit()
        for tree in created:
            db.refresh(tree)

    return created


def get_skill_trees(db: Session, user_id: uuid.UUID, domain: Optional[str] = None) -> list[dict]:
    """
    Get all skill trees for a user, optionally filtered by domain.

    Args:
        db: Database session.
        user_id: The user's UUID.
        domain: Optional domain filter.

    Returns:
        List of skill tree dicts with node unlock states.
    """
    query = db.query(SkillTree).filter(SkillTree.user_id == user_id)
    if domain:
        query = query.filter(SkillTree.domain == domain)

    trees = query.all()

    # If no trees exist, seed them
    if not trees:
        seed_skill_trees(db, user_id)
        trees = query.all()

    result = []
    for tree in trees:
        result.append({
            "id": str(tree.id),
            "domain": tree.domain,
            "tree_data": tree.tree_data,
            "updated_at": tree.updated_at.isoformat() if tree.updated_at else None,
        })

    return result

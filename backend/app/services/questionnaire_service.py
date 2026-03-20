# LeveledLife Chronicle — Questionnaire Service (P2-09, P2-10)
# Version: v0.3.0
#
# Manages daily check-in and weekly review questionnaires.
# Each submission generates XP based on the depth of responses.

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.questionnaire_response import QuestionnaireResponse
from app.services.leveling_service import log_xp


# ---- Questionnaire Templates ----
# These define the questions asked in daily and weekly questionnaires.
# The frontend will render these; the backend validates and scores them.

DAILY_TEMPLATE = {
    "type": "daily",
    "title": "Daily Check-In",
    "description": "Quick reflection on your day (2-3 minutes)",
    "base_xp": 25,  # XP just for completing it
    "questions": [
        {
            "id": "d1",
            "text": "What did you accomplish today?",
            "type": "text",
            "xp_bonus": 10,  # Extra XP for detailed answers
        },
        {
            "id": "d2",
            "text": "Energy level (1-10)",
            "type": "scale",
            "min": 1,
            "max": 10,
            "xp_bonus": 5,
        },
        {
            "id": "d3",
            "text": "What skill did you practice most today?",
            "type": "text",
            "xp_bonus": 10,
        },
        {
            "id": "d4",
            "text": "One thing you want to improve tomorrow?",
            "type": "text",
            "xp_bonus": 10,
        },
    ],
}

WEEKLY_TEMPLATE = {
    "type": "weekly",
    "title": "Weekly Review",
    "description": "Deep reflection on your week's progress (10-15 minutes)",
    "base_xp": 100,  # Higher XP for the weekly commitment
    "questions": [
        {
            "id": "w1",
            "text": "Summarize your biggest wins this week",
            "type": "text",
            "xp_bonus": 25,
        },
        {
            "id": "w2",
            "text": "What challenges did you face?",
            "type": "text",
            "xp_bonus": 20,
        },
        {
            "id": "w3",
            "text": "Rate your overall productivity (1-10)",
            "type": "scale",
            "min": 1,
            "max": 10,
            "xp_bonus": 10,
        },
        {
            "id": "w4",
            "text": "Which skill domains did you focus on?",
            "type": "multi_select",
            "options": ["Business", "Technical", "Creative", "Fitness", "Finance", "Learning"],
            "xp_bonus": 15,
        },
        {
            "id": "w5",
            "text": "What are your top 3 goals for next week?",
            "type": "text",
            "xp_bonus": 25,
        },
        {
            "id": "w6",
            "text": "Any skills you want to start or improve?",
            "type": "text",
            "xp_bonus": 15,
        },
    ],
}


def get_questionnaire_template(response_type: str) -> Optional[dict]:
    """
    Get the questionnaire template for a given type.

    Args:
        response_type: "daily" or "weekly".

    Returns:
        The template dict, or None if type is invalid.
    """
    if response_type == "daily":
        return DAILY_TEMPLATE
    elif response_type == "weekly":
        return WEEKLY_TEMPLATE
    return None


def calculate_questionnaire_xp(response_type: str, responses: dict) -> int:
    """
    Calculate XP earned from a questionnaire submission.

    XP = base_xp + sum of xp_bonus for each answered question.
    Text answers must be at least 10 characters to earn their bonus.
    Scale answers always earn their bonus if provided.

    Args:
        response_type: "daily" or "weekly".
        responses: Dict of question_id → answer pairs.

    Returns:
        Total XP earned from this submission.
    """
    template = get_questionnaire_template(response_type)
    if not template:
        return 0

    total_xp = template["base_xp"]

    # Award bonus XP for each sufficiently answered question
    for question in template["questions"]:
        answer = responses.get(question["id"])
        if answer is not None:
            # Text answers need at least 10 chars to earn bonus
            if question["type"] == "text" and isinstance(answer, str) and len(answer) >= 10:
                total_xp += question["xp_bonus"]
            # Scale and multi_select always earn bonus if provided
            elif question["type"] in ("scale", "multi_select"):
                total_xp += question["xp_bonus"]

    return total_xp


def submit_questionnaire(
    db: Session,
    user_id: uuid.UUID,
    response_type: str,
    responses: dict,
) -> dict:
    """
    Submit a completed questionnaire and award XP.

    Args:
        db: Database session.
        user_id: The user submitting.
        response_type: "daily" or "weekly".
        responses: Dict of question_id → answer pairs.

    Returns:
        Dict with questionnaire ID, XP earned, and leveling results.
    """
    # Calculate XP from the responses
    xp_earned = calculate_questionnaire_xp(response_type, responses)

    # Save the questionnaire response
    qr = QuestionnaireResponse(
        user_id=user_id,
        response_type=response_type,
        responses=responses,
        xp_generated=xp_earned,
    )
    db.add(qr)
    db.commit()
    db.refresh(qr)

    # Award the XP via the leveling service
    xp_result = log_xp(
        db=db,
        user_id=user_id,
        xp_amount=xp_earned,
        source="questionnaire",
    )

    return {
        "questionnaire_id": str(qr.id),
        "response_type": response_type,
        "xp_earned": xp_earned,
        "xp_result": xp_result,
    }

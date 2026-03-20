# LeveledLife Chronicle — Gamification Schemas (P2-06, P2-07, P2-10, P2-12)
# Version: v0.3.0
#
# Pydantic models for request/response validation on gamification endpoints.
# These define the exact shape of data the API accepts and returns.

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ---- XP Logging ----

class XPLogRequest(BaseModel):
    """Request body for POST /xp/log — manually log XP for a user."""
    xp_amount: int = Field(..., gt=0, description="Amount of XP to award (must be positive)")
    skill_domain: Optional[str] = Field(None, description="Skill domain (e.g., 'Technical')")
    skill_name: Optional[str] = Field(None, description="Specific skill name (e.g., 'Python')")
    source: str = Field("manual", description="Source of XP: 'manual', 'journal', 'questionnaire'")


class XPLogResponse(BaseModel):
    """Response from POST /xp/log with level-up and class change info."""
    xp_awarded: int
    source: str
    global_level_up: bool
    skill_level_up: bool
    class_changed: bool
    old_global_level: Optional[int] = None
    new_global_level: Optional[int] = None
    old_skill_level: Optional[int] = None
    new_skill_level: Optional[int] = None
    old_class: Optional[str] = None
    new_class: Optional[str] = None
    global_progress: Optional[dict] = None

    class Config:
        from_attributes = True


# ---- Character Status ----

class SkillSummary(BaseModel):
    """Summary of a single skill for the status screen."""
    domain: str
    name: str
    level: int
    xp: int
    progress: Optional[dict] = None


class CharacterStatusResponse(BaseModel):
    """Response from GET /character/status — full character sheet."""
    user_id: str
    display_name: str
    global_level: int
    global_xp: int
    character_class: Optional[str] = None
    subclass: Optional[str] = None
    global_progress: dict
    top_skills: list[SkillSummary]
    total_achievements: int
    recent_achievements: list[dict]


# ---- Achievements ----

class AchievementCreate(BaseModel):
    """Request body for creating a manual achievement."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    xp_awarded: int = Field(0, ge=0)
    skill_domain: Optional[str] = None
    auto_confirm: bool = Field(False, description="If true, immediately confirm and award XP")


class AchievementResponse(BaseModel):
    """Response for a single achievement."""
    id: str
    title: str
    description: Optional[str] = None
    xp_awarded: int
    skill_domain: Optional[str] = None
    source: str
    confidence: Optional[float] = None
    confirmed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AchievementConfirmResponse(BaseModel):
    """Response from confirming an achievement."""
    achievement_id: str
    title: str
    xp_awarded: int
    xp_result: Optional[dict] = None


# ---- Questionnaires ----

class QuestionnaireSubmitRequest(BaseModel):
    """Request body for submitting a questionnaire."""
    response_type: str = Field(..., pattern="^(daily|weekly)$", description="'daily' or 'weekly'")
    responses: dict = Field(..., description="Dict of question_id → answer")


class QuestionnaireSubmitResponse(BaseModel):
    """Response from submitting a questionnaire."""
    questionnaire_id: str
    response_type: str
    xp_earned: int
    xp_result: Optional[dict] = None

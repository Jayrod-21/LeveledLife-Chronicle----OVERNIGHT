# LeveledLife Chronicle — Journal Schemas (P3-03, P3-08, P3-11, P3-12)
# Version: v0.4.0
#
# Pydantic models for journal-related API endpoints.

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class JournalEntryResponse(BaseModel):
    """Response schema for a single journal entry."""
    id: str
    user_id: str
    voice_url: Optional[str] = None
    transcript: Optional[str] = None
    analysis: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True


class JournalEntryCreate(BaseModel):
    """Request body for creating a text-based journal entry (no voice)."""
    transcript: str = Field(..., min_length=1, description="Journal entry text")


class JournalEntryUpdate(BaseModel):
    """Request body for updating a journal entry."""
    transcript: Optional[str] = None


class JournalUploadResponse(BaseModel):
    """Response from uploading and processing a voice journal entry."""
    id: str
    voice_url: str
    transcript: Optional[str] = None
    analysis: Optional[dict] = None
    achievements_detected: list[dict] = []
    created_at: datetime


class NarrativeResponse(BaseModel):
    """Response schema for a narrative entry."""
    id: str
    user_id: str
    content: str
    date_range_start: str
    date_range_end: str
    created_at: datetime

    class Config:
        from_attributes = True


class JournalTimelineResponse(BaseModel):
    """Paginated timeline of journal entries."""
    entries: list[JournalEntryResponse]
    total: int
    page: int
    page_size: int
    has_more: bool

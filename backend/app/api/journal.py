# LeveledLife Chronicle — Journal API Endpoints (P3-01 to P3-12)
# Version: v0.4.0
#
# Complete journal lifecycle: upload audio, transcribe, analyze,
# extract achievements, CRUD operations, timeline, and narrative.

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.config import settings
from app.core.database import get_db
from app.models.journal_entry import JournalEntry
from app.models.narrative_entry import NarrativeEntry
from app.models.user import User
from app.schemas.journal import (
    JournalEntryResponse,
    JournalEntryCreate,
    JournalEntryUpdate,
    JournalUploadResponse,
    NarrativeResponse,
    JournalTimelineResponse,
)
from app.services.transcription_service import save_audio_file, transcribe_audio
from app.services.journal_analysis_service import (
    analyze_journal_entry,
    extract_achievements_from_analysis,
)
from app.services.achievement_service import create_achievement
from app.services.narrative_service import generate_narrative

# Create the router for journal endpoints
router = APIRouter(prefix="/journal", tags=["journal"])


def get_default_user_id() -> uuid.UUID:
    """Get the default user ID for v1 single-user mode."""
    return uuid.UUID(settings.default_user_id)


# ---- Voice Upload & Transcription (P3-01, P3-02) ----

@router.post("/upload-audio", response_model=JournalUploadResponse)
async def upload_audio(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Upload a voice recording, transcribe it, and analyze the content.

    Full pipeline:
    1. Save the audio file to disk
    2. Transcribe via Whisper API
    3. Analyze transcript via Claude Sonnet
    4. Detect and create achievement candidates
    5. Return the complete journal entry with analysis
    """
    user_id = get_default_user_id()

    # Step 1: Save the uploaded audio file
    content = await file.read()
    voice_url = await save_audio_file(content, file.filename or "recording.wav", user_id)

    # Step 2: Transcribe the audio
    transcript = await transcribe_audio(voice_url)

    # Step 3: Analyze the transcript with Claude
    analysis = None
    achievements_detected = []
    if transcript:
        analysis = await analyze_journal_entry(transcript)

        # Step 4: Extract and create achievement candidates
        if analysis:
            raw_achievements = extract_achievements_from_analysis(analysis)
            for ach in raw_achievements:
                created = create_achievement(
                    db=db,
                    user_id=user_id,
                    title=ach["description"][:200],
                    description=ach["description"],
                    xp_awarded=ach["suggested_xp"],
                    skill_domain=ach["skill_domain"],
                    source="journal",
                    confidence=ach["confidence"],
                    auto_confirm=False,  # Always require user confirmation
                )
                achievements_detected.append({
                    "id": str(created.id),
                    "description": ach["description"],
                    "skill_domain": ach["skill_domain"],
                    "suggested_xp": ach["suggested_xp"],
                    "confidence": ach["confidence"],
                    "auto_prompt": ach["auto_prompt"],
                })

    # Step 5: Save the journal entry
    entry = JournalEntry(
        user_id=user_id,
        voice_url=voice_url,
        transcript=transcript,
        analysis=analysis,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)

    return JournalUploadResponse(
        id=str(entry.id),
        voice_url=voice_url,
        transcript=transcript,
        analysis=analysis,
        achievements_detected=achievements_detected,
        created_at=entry.created_at,
    )


# ---- Text Journal Entry (for when you want to type instead of speak) ----

@router.post("/entries", response_model=JournalUploadResponse)
async def create_journal_entry(
    request: JournalEntryCreate,
    db: Session = Depends(get_db),
):
    """
    Create a text-based journal entry (no voice recording).

    Runs the same analysis pipeline as voice entries, just without
    the transcription step.
    """
    user_id = get_default_user_id()

    # Analyze the text
    analysis = await analyze_journal_entry(request.transcript)

    # Extract achievements
    achievements_detected = []
    if analysis:
        raw_achievements = extract_achievements_from_analysis(analysis)
        for ach in raw_achievements:
            created = create_achievement(
                db=db,
                user_id=user_id,
                title=ach["description"][:200],
                description=ach["description"],
                xp_awarded=ach["suggested_xp"],
                skill_domain=ach["skill_domain"],
                source="journal",
                confidence=ach["confidence"],
                auto_confirm=False,
            )
            achievements_detected.append({
                "id": str(created.id),
                "description": ach["description"],
                "skill_domain": ach["skill_domain"],
                "suggested_xp": ach["suggested_xp"],
                "confidence": ach["confidence"],
                "auto_prompt": ach["auto_prompt"],
            })

    # Save the entry
    entry = JournalEntry(
        user_id=user_id,
        voice_url=None,
        transcript=request.transcript,
        analysis=analysis,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)

    return JournalUploadResponse(
        id=str(entry.id),
        voice_url="",
        transcript=entry.transcript,
        analysis=analysis,
        achievements_detected=achievements_detected,
        created_at=entry.created_at,
    )


# ---- Journal CRUD (P3-11) ----

@router.get("/entries", response_model=list[JournalEntryResponse])
def list_journal_entries(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """List journal entries with pagination, most recent first."""
    user_id = get_default_user_id()
    entries = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == user_id)
        .order_by(JournalEntry.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [
        JournalEntryResponse(
            id=str(e.id),
            user_id=str(e.user_id),
            voice_url=e.voice_url,
            transcript=e.transcript,
            analysis=e.analysis,
            created_at=e.created_at,
        )
        for e in entries
    ]


@router.get("/entries/{entry_id}", response_model=JournalEntryResponse)
def get_journal_entry(entry_id: str, db: Session = Depends(get_db)):
    """Get a single journal entry by ID."""
    user_id = get_default_user_id()
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == uuid.UUID(entry_id),
        JournalEntry.user_id == user_id,
    ).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    return JournalEntryResponse(
        id=str(entry.id),
        user_id=str(entry.user_id),
        voice_url=entry.voice_url,
        transcript=entry.transcript,
        analysis=entry.analysis,
        created_at=entry.created_at,
    )


@router.put("/entries/{entry_id}", response_model=JournalEntryResponse)
def update_journal_entry(
    entry_id: str,
    request: JournalEntryUpdate,
    db: Session = Depends(get_db),
):
    """Update a journal entry's transcript."""
    user_id = get_default_user_id()
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == uuid.UUID(entry_id),
        JournalEntry.user_id == user_id,
    ).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")

    if request.transcript is not None:
        entry.transcript = request.transcript

    db.commit()
    db.refresh(entry)
    return JournalEntryResponse(
        id=str(entry.id),
        user_id=str(entry.user_id),
        voice_url=entry.voice_url,
        transcript=entry.transcript,
        analysis=entry.analysis,
        created_at=entry.created_at,
    )


@router.delete("/entries/{entry_id}")
def delete_journal_entry(entry_id: str, db: Session = Depends(get_db)):
    """Delete a journal entry."""
    user_id = get_default_user_id()
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == uuid.UUID(entry_id),
        JournalEntry.user_id == user_id,
    ).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")

    db.delete(entry)
    db.commit()
    return {"detail": "Journal entry deleted"}


# ---- Journal Timeline (P3-12) ----

@router.get("/timeline", response_model=JournalTimelineResponse)
def get_journal_timeline(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """
    Get paginated journal timeline for the Chronicle view.

    Returns entries ordered chronologically with pagination metadata.
    """
    user_id = get_default_user_id()

    # Count total entries
    total = (
        db.query(func.count(JournalEntry.id))
        .filter(JournalEntry.user_id == user_id)
        .scalar()
    ) or 0

    # Fetch the page
    offset = (page - 1) * page_size
    entries = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == user_id)
        .order_by(JournalEntry.created_at.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )

    return JournalTimelineResponse(
        entries=[
            JournalEntryResponse(
                id=str(e.id),
                user_id=str(e.user_id),
                voice_url=e.voice_url,
                transcript=e.transcript,
                analysis=e.analysis,
                created_at=e.created_at,
            )
            for e in entries
        ],
        total=total,
        page=page,
        page_size=page_size,
        has_more=(offset + page_size) < total,
    )


# ---- Narrative Endpoints (P3-09, P3-10) ----

@router.post("/narrative/generate", response_model=NarrativeResponse)
async def generate_narrative_endpoint(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """
    Generate a new narrative from recent journal entries.

    Aggregates journal summaries from the specified period and generates
    epic third-person prose using Claude.
    """
    user_id = get_default_user_id()
    user = db.query(User).filter(User.id == user_id).first()
    display_name = user.display_name if user else "The Player"

    narrative = await generate_narrative(db, user_id, display_name, days)
    if not narrative:
        raise HTTPException(
            status_code=404,
            detail="No journal entries found in the specified period",
        )

    return NarrativeResponse(
        id=str(narrative.id),
        user_id=str(narrative.user_id),
        content=narrative.content,
        date_range_start=str(narrative.date_range_start),
        date_range_end=str(narrative.date_range_end),
        created_at=narrative.created_at,
    )


@router.get("/narratives", response_model=list[NarrativeResponse])
def list_narratives(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """List all narrative entries, most recent first."""
    user_id = get_default_user_id()
    narratives = (
        db.query(NarrativeEntry)
        .filter(NarrativeEntry.user_id == user_id)
        .order_by(NarrativeEntry.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        NarrativeResponse(
            id=str(n.id),
            user_id=str(n.user_id),
            content=n.content,
            date_range_start=str(n.date_range_start),
            date_range_end=str(n.date_range_end),
            created_at=n.created_at,
        )
        for n in narratives
    ]

# LeveledLife Chronicle — Narrative Generation Service (P3-09, P3-10)
# Version: v0.4.0
#
# Generates autobiography-style narrative prose from journal entries.
# Runs as a weekly batch job, aggregating the last 30 days of journal
# summaries into 3-5 paragraphs of third-person epic storytelling.

import uuid
import json
from datetime import datetime, timedelta, date
from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.journal_entry import JournalEntry
from app.models.narrative_entry import NarrativeEntry

# ---- Narrative Generation Prompt ----
NARRATIVE_PROMPT = """You are a narrative writer for a gamified life tracking system called LeveledLife Chronicle.
Your job is to write an autobiography-style narrative based on journal entry summaries.

WRITING STYLE:
- Third person, epic prose (think: "In the early weeks of spring, he forged ahead...")
- Dramatic but grounded — celebrate real achievements without exaggeration
- Weave together different life themes into a cohesive story
- 3-5 paragraphs, approximately 300-500 words
- Reference specific accomplishments and growth areas
- End on a forward-looking note about what's next

The user's display name is: {display_name}

Here are the journal entry summaries from the past {days} days:

{summaries}

Write the narrative now. Output ONLY the narrative text, no headers or metadata."""


async def generate_narrative(
    db: Session,
    user_id: uuid.UUID,
    display_name: str,
    days: int = 30,
) -> Optional[NarrativeEntry]:
    """
    Generate a narrative entry from recent journal summaries.

    Aggregates journal entries from the specified period, extracts their
    summaries, and sends them to Claude for narrative generation.

    Args:
        db: Database session.
        user_id: The user to generate a narrative for.
        display_name: User's display name for the narrative.
        days: Number of days to look back (default 30).

    Returns:
        The created NarrativeEntry, or None if no entries exist.
    """
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    # Fetch journal entries from the period
    entries = (
        db.query(JournalEntry)
        .filter(
            JournalEntry.user_id == user_id,
            JournalEntry.created_at >= start_date,
            JournalEntry.created_at <= end_date,
        )
        .order_by(JournalEntry.created_at.asc())
        .all()
    )

    if not entries:
        return None

    # Extract summaries from analysis JSON
    summaries = []
    for entry in entries:
        entry_date = entry.created_at.strftime("%Y-%m-%d")
        if entry.analysis and isinstance(entry.analysis, dict):
            summary = entry.analysis.get("summary", "No summary available")
            tone = entry.analysis.get("tone", "unknown")
            themes = entry.analysis.get("themes", [])
            summaries.append(
                f"[{entry_date}] (Tone: {tone}, Themes: {', '.join(themes)})\n{summary}"
            )
        elif entry.transcript:
            # Fallback: use first 200 chars of transcript if no analysis
            snippet = entry.transcript[:200]
            summaries.append(f"[{entry_date}] {snippet}")

    if not summaries:
        return None

    summaries_text = "\n\n".join(summaries)

    # Generate narrative via Claude
    narrative_text = await _call_claude_narrative(display_name, days, summaries_text)

    # Save the narrative entry
    narrative = NarrativeEntry(
        user_id=user_id,
        content=narrative_text,
        date_range_start=start_date.date(),
        date_range_end=end_date.date(),
    )
    db.add(narrative)
    db.commit()
    db.refresh(narrative)

    return narrative


async def _call_claude_narrative(display_name: str, days: int, summaries: str) -> str:
    """
    Call Claude to generate narrative prose from journal summaries.

    Args:
        display_name: User's name for the narrative.
        days: Number of days the narrative covers.
        summaries: Formatted string of journal summaries.

    Returns:
        The generated narrative text.
    """
    # Check if API key is configured
    if not settings.anthropic_api_key or settings.anthropic_api_key.startswith("your-"):
        return _generate_placeholder_narrative(display_name, days)

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

        message = client.messages.create(
            model=settings.claude_model,
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": NARRATIVE_PROMPT.format(
                        display_name=display_name,
                        days=days,
                        summaries=summaries,
                    ),
                }
            ],
        )

        return message.content[0].text.strip()

    except Exception as e:
        print(f"[Narrative Error] Claude API call failed: {e}")
        return _generate_placeholder_narrative(display_name, days)


def _generate_placeholder_narrative(display_name: str, days: int) -> str:
    """
    Generate a placeholder narrative for development/testing.

    Args:
        display_name: User's name.
        days: Number of days covered.

    Returns:
        Placeholder narrative text.
    """
    return (
        f"[DEV MODE - API key not configured]\n\n"
        f"In the chronicles of {display_name}, the past {days} days marked a period of "
        f"steady growth and quiet determination. Each day brought new challenges, "
        f"and each challenge was met with resolve.\n\n"
        f"The journey continues, and the system watches with anticipation."
    )

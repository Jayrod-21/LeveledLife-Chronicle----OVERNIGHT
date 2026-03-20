# LeveledLife Chronicle — Journal Analysis Service (P3-04, P3-05, P3-06)
# Version: v0.4.0
#
# Uses Claude Sonnet to analyze journal transcripts and extract:
# - Tone and emotion scores
# - Life themes
# - Achievement candidates with XP suggestions
# - Summary of the entry
#
# This is the AI brain of the gamification pipeline.

import json
from typing import Optional

from app.core.config import settings

# ---- Analysis Prompt ----
# This structured prompt tells Claude exactly what to extract from journal entries.
# The output must be valid JSON matching the schema defined in the project spec.
ANALYSIS_PROMPT = """You are an AI assistant for a gamified life tracking system called LeveledLife Chronicle.
Analyze the following journal entry transcript and extract structured data.

You MUST respond with ONLY valid JSON matching this exact schema (no other text):
{
    "tone": "string describing overall emotional tone (e.g., motivated, stressed, reflective, excited, tired)",
    "emotion_score": {
        "positive": 0.0 to 1.0,
        "negative": 0.0 to 1.0,
        "neutral": 0.0 to 1.0
    },
    "themes": ["array", "of", "detected", "life", "themes"],
    "achievements": [
        {
            "description": "what was accomplished",
            "skill_domain": "one of: Business, Strategy, Technical, Creative, Fitness, Finance, Learning, Research",
            "suggested_xp": integer between 10 and 500,
            "confidence": 0.0 to 1.0
        }
    ],
    "summary": "2-3 sentence summary of the journal entry"
}

Rules for achievement detection:
- Only flag concrete accomplishments (completed a project, learned a new skill, hit a fitness goal, etc.)
- Set confidence > 0.7 for clear, unambiguous achievements
- Set confidence < 0.7 for vague or uncertain mentions
- suggested_xp should reflect the magnitude of the achievement:
  - Small wins (read an article, short workout): 10-50 XP
  - Medium accomplishments (completed a task, learned something new): 50-150 XP
  - Major achievements (finished a project, reached a milestone): 150-500 XP
- skill_domain must be one of the predefined domains listed above

JOURNAL ENTRY TRANSCRIPT:
{transcript}"""


async def analyze_journal_entry(transcript: str) -> Optional[dict]:
    """
    Analyze a journal transcript using Claude Sonnet to extract structured data.

    Sends the transcript to Claude with a structured prompt and parses
    the JSON response into a Python dict. Falls back to a placeholder
    analysis if the API key is not configured.

    Args:
        transcript: The raw transcript text from Whisper.

    Returns:
        Structured analysis dict matching the schema above, or None on failure.
    """
    # Check if Anthropic API key is configured
    if not settings.anthropic_api_key or settings.anthropic_api_key.startswith("your-"):
        # Return a development placeholder when no API key is set
        return _generate_placeholder_analysis(transcript)

    try:
        # Import here to avoid ImportError when anthropic isn't needed
        import anthropic

        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

        # Send the analysis prompt to Claude
        message = client.messages.create(
            model=settings.claude_model,
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": ANALYSIS_PROMPT.format(transcript=transcript),
                }
            ],
        )

        # Extract the text response
        response_text = message.content[0].text.strip()

        # Parse the JSON response
        # Claude sometimes wraps JSON in markdown code blocks — strip those
        if response_text.startswith("```"):
            # Remove markdown code block wrapper
            lines = response_text.split("\n")
            response_text = "\n".join(lines[1:-1])

        analysis = json.loads(response_text)
        return analysis

    except json.JSONDecodeError as e:
        print(f"[Analysis Error] Failed to parse Claude response as JSON: {e}")
        return _generate_placeholder_analysis(transcript)
    except Exception as e:
        print(f"[Analysis Error] Claude API call failed: {e}")
        return _generate_placeholder_analysis(transcript)


def _generate_placeholder_analysis(transcript: str) -> dict:
    """
    Generate a placeholder analysis for development/testing.

    Used when the Anthropic API key is not configured or the API call fails.
    Provides a reasonable default structure so the rest of the pipeline works.

    Args:
        transcript: The transcript text (used to generate a basic summary).

    Returns:
        A placeholder analysis dict matching the expected schema.
    """
    # Create a basic summary from the first 200 characters
    summary = transcript[:200] + "..." if len(transcript) > 200 else transcript

    return {
        "tone": "neutral",
        "emotion_score": {
            "positive": 0.33,
            "negative": 0.33,
            "neutral": 0.34,
        },
        "themes": ["general"],
        "achievements": [],
        "summary": f"[DEV MODE - API key not configured] Entry: {summary}",
    }


def extract_achievements_from_analysis(analysis: dict) -> list[dict]:
    """
    Extract achievement candidates from a journal analysis.

    Separates achievements into two groups based on confidence:
    - High confidence (>0.7): should be prompted to user for immediate confirmation
    - Low confidence (<0.7): silently queued for weekly review

    Args:
        analysis: The structured analysis dict from Claude.

    Returns:
        List of achievement dicts with an added "auto_prompt" flag.
    """
    achievements = analysis.get("achievements", [])
    result = []

    for achievement in achievements:
        confidence = achievement.get("confidence", 0)
        result.append({
            "description": achievement.get("description", ""),
            "skill_domain": achievement.get("skill_domain"),
            "suggested_xp": achievement.get("suggested_xp", 25),
            "confidence": confidence,
            # High confidence = prompt user immediately; low = queue for weekly review
            "auto_prompt": confidence > 0.7,
        })

    return result

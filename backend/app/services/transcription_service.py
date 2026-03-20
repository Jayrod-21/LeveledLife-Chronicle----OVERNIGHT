# LeveledLife Chronicle — Transcription Service (P3-01, P3-02)
# Version: v0.4.0
#
# Handles voice file upload and transcription via OpenAI Whisper API.
# Pipeline: audio file → Whisper API → raw transcript text.

import os
import uuid
from pathlib import Path
from typing import Optional

from app.core.config import settings

# Directory for storing uploaded audio files
UPLOAD_DIR = Path("/app/uploads/audio")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def save_audio_file(file_content: bytes, filename: str, user_id: uuid.UUID) -> str:
    """
    Save an uploaded audio file to the server filesystem.

    Files are organized by user_id to support future multi-user mode.
    The filename is prefixed with a UUID to prevent collisions.

    Args:
        file_content: Raw bytes of the audio file.
        filename: Original filename from the upload.
        user_id: The user who uploaded the file.

    Returns:
        The file path where the audio was saved.
    """
    # Create user-specific directory
    user_dir = UPLOAD_DIR / str(user_id)
    user_dir.mkdir(parents=True, exist_ok=True)

    # Generate a unique filename to avoid collisions
    file_ext = Path(filename).suffix or ".wav"
    unique_name = f"{uuid.uuid4()}{file_ext}"
    file_path = user_dir / unique_name

    # Write the file to disk
    with open(file_path, "wb") as f:
        f.write(file_content)

    return str(file_path)


async def transcribe_audio(file_path: str) -> Optional[str]:
    """
    Transcribe an audio file using the OpenAI Whisper API.

    Sends the audio file to Whisper and returns the raw transcript text.
    If the API key is not configured, returns a placeholder message
    (useful for development/testing without API access).

    Args:
        file_path: Path to the audio file on disk.

    Returns:
        The transcribed text, or None if transcription failed.
    """
    # Check if OpenAI API key is configured
    if not settings.openai_api_key or settings.openai_api_key.startswith("sk-your"):
        # Return a development placeholder when no API key is set
        return "[DEV MODE] Whisper API key not configured. This is a placeholder transcript. Configure OPENAI_API_KEY in .env to enable real transcription."

    try:
        # Import here to avoid ImportError if openai isn't needed
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)

        # Open the audio file and send it to Whisper
        with open(file_path, "rb") as audio_file:
            # Use the whisper-1 model for transcription
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text",
            )

        return transcript

    except Exception as e:
        # Log the error but don't crash — return None so caller can handle
        print(f"[Transcription Error] Failed to transcribe {file_path}: {e}")
        return None

"""
Module: stt.py
Purpose: High-performance Speech-to-Text pipeline for TrueSeva.
Primary: Groq Whisper (`whisper-large-v3`)
Fallback: Google Gemini (`GEMINI_API_KEY`)
"""

import os
import io
import base64
import logging
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
from dotenv import load_dotenv
import httpx
from groq import Groq
from .languages import detect_language

# Ensure .env is loaded
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()

logger = logging.getLogger("trueseva.stt")

# Maximum allowed audio upload: 25 MB
MAX_AUDIO_SIZE_BYTES = 25 * 1024 * 1024

SUPPORTED_AUDIO_EXTENSIONS = {
    ".webm", ".wav", ".mp3", ".m4a", ".ogg", ".flac", ".mp4", ".mpeg"
}

MIME_MAP = {
    ".webm": "audio/webm",
    ".wav": "audio/wav",
    ".mp3": "audio/mp3",
    ".m4a": "audio/m4a",
    ".ogg": "audio/ogg",
    ".flac": "audio/flac",
    ".mp4": "audio/mp4",
}

def validate_audio_file(file_bytes: bytes, filename: str) -> Tuple[bool, Optional[str]]:
    """Validates audio file size and extension, providing clear, non-technical error messages."""
    if not file_bytes or len(file_bytes) < 100:
        return False, "No voice was recorded. Please tap the microphone and speak again."

    if len(file_bytes) > MAX_AUDIO_SIZE_BYTES:
        return False, "Audio recording is too large (maximum limit is 25 MB). Please record a shorter message."

    ext = Path(filename).suffix.lower()
    if ext and ext not in SUPPORTED_AUDIO_EXTENSIONS:
        return False, "Unsupported audio format. Supported formats are WEBM, WAV, MP3, M4A, OGG, and FLAC."

    return True, None

def transcribe_with_groq(file_bytes: bytes, filename: str, content_type: str) -> Optional[str]:
    """Transcribes audio using Groq Whisper (model='whisper-large-v3')."""
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not groq_api_key or "your_" in groq_api_key or "placeholder" in groq_api_key:
        logger.info("[STT] GROQ_API_KEY not configured or placeholder ('key not set'). Skipping Groq Whisper.")
        return None

    try:
        client = Groq(api_key=groq_api_key, timeout=25.0)

        # Groq client expects a file-like tuple (filename, bytes, content_type)
        ext = Path(filename).suffix.lower() or ".webm"
        safe_filename = f"audio{ext}"
        actual_mime = content_type or MIME_MAP.get(ext, "audio/webm")

        audio_file_tuple = (safe_filename, file_bytes, actual_mime)

        transcription = client.audio.transcriptions.create(
            file=audio_file_tuple,
            model="whisper-large-v3",
            response_format="json",
            temperature=0.0
        )

        text = getattr(transcription, "text", "") or transcription.get("text", "")
        return text.strip() if text else None
    except Exception as e:
        logger.warning(f"[STT] Groq Whisper transcription error: {e}. Falling back to Gemini.")
        return None

def transcribe_with_gemini(file_bytes: bytes, filename: str, content_type: str) -> Optional[str]:
    """Fallback: Transcribes audio using Google Gemini API (`GEMINI_API_KEY`)."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not gemini_key or "your_" in gemini_key or "placeholder" in gemini_key:
        logger.warning("[STT] GEMINI_API_KEY not configured or placeholder ('key not set'). Cannot perform Gemini audio fallback.")
        return None

    ext = Path(filename).suffix.lower() or ".webm"
    mime_type = content_type or MIME_MAP.get(ext, "audio/webm")
    # Clean webm codecs parameter if present (e.g. 'audio/webm;codecs=opus' -> 'audio/webm')
    mime_type = mime_type.split(";")[0].strip()

    b64_audio = base64.b64encode(file_bytes).decode("utf-8")

    # Call Gemini REST API directly using httpx
    for model_name in ["gemini-2.5-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={gemini_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": (
                                "You are an accurate multilingual speech-to-text transcriber for TrueSeva. "
                                "Transcribe the spoken audio verbatim in the speaker's original language "
                                "(Hindi, Telugu, Tamil, English, or Hinglish). "
                                "Output ONLY the transcribed words. Do not add quotes, notes, or explanations."
                            )
                        },
                        {
                            "inlineData": {
                                "mimeType": mime_type,
                                "data": b64_audio
                            }
                        }
                    ]
                }
            ]
        }

        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts and "text" in parts[0]:
                            transcript = parts[0]["text"].strip()
                            logger.info(f"[STT] Successfully transcribed audio via Gemini fallback ({model_name}).")
                            return transcript
                else:
                    logger.warning(f"[STT] Gemini {model_name} HTTP {resp.status_code}: {resp.text[:160]}")
        except Exception as e:
            logger.warning(f"[STT] Gemini {model_name} request error: {e}")

    return None

def process_audio_stt(
    file_bytes: bytes,
    filename: str = "audio.webm",
    content_type: str = "audio/webm"
) -> Dict[str, Any]:
    """
    Main Speech-to-Text Pipeline:
    1. Validates audio parameters
    2. Primary: Groq Whisper (`whisper-large-v3`)
    3. Secondary: Gemini Audio Fallback (`GEMINI_API_KEY`)
    4. Automatically detects spoken language from transcript
    """
    is_valid, error_msg = validate_audio_file(file_bytes, filename)
    if not is_valid:
        return {
            "success": False,
            "transcript": "",
            "error": error_msg,
            "engine": "none",
            "detected_language": "en"
        }

    # 1. Try Groq Whisper (Primary)
    transcript = transcribe_with_groq(file_bytes, filename, content_type)
    engine_used = "groq"

    # 2. Try Gemini Fallback if Groq failed or wasn't configured
    if not transcript:
        transcript = transcribe_with_gemini(file_bytes, filename, content_type)
        engine_used = "gemini"

    if not transcript:
        return {
            "success": False,
            "transcript": "",
            "error": "Could not hear your voice clearly. Please tap the microphone and speak again.",
            "engine": "failed",
            "detected_language": "en"
        }

    detected_lang = detect_language(transcript)

    return {
        "success": True,
        "transcript": transcript,
        "engine": engine_used,
        "detected_language": detected_lang,
        "error": None
    }

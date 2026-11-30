"""
TrueSeva Conversation RAG & Follow-up Grounding Engine
Grounds conversation turns in:
1. Current session state (active_flow, context_slots, offered_options)
2. Recent conversation messages from chat_messages
3. Past citizen history from MongoDB Atlas
Solves the context-reset bug: follow-up questions like "tell me both train timings",
"what is the fare?", "which train is earlier?" answer directly from offered_options
without resetting the flow.
"""

import os
import re
import json
import logging
from typing import Dict, Any, Optional, List
import httpx
from .languages import (
    detect_language,
    LANG_ENGLISH,
    LANG_HINDI,
    LANG_HINGLISH,
    LANG_TELUGU,
    LANG_TAMIL
)

logger = logging.getLogger("trueseva_rag")
logging.basicConfig(level=logging.INFO)

GEMINI_MODELS = [
    os.getenv("GEMINI_MODEL", "gemini-2.5-pro"),
    "gemini-2.5-pro",
    "gemini-2.5-flash",
    "gemini-1.5-pro",
    "gemini-1.5-flash",
    "gemini-pro"
]

RESTART_KEYWORDS = [
    "start again", "new search", "shuru se", "shuru se karo", "phir se",
    "cancel", "reset", "start over", "nayee search", "naya search",
    "modhati nunchi", "marubadiyum", "marupadiyum"
]

def is_explicit_restart(transcript: str) -> bool:
    """Checks if the user explicitly commanded to cancel or start over from scratch."""
    cleaned = transcript.lower().strip()
    return any(k in cleaned for k in RESTART_KEYWORDS)

def call_gemini_rag(prompt: str) -> Optional[Dict[str, Any]]:
    """Calls Google Gemini API with JSON output mode."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not gemini_key or "your_" in gemini_key or "placeholder" in gemini_key:
        return None

    for model_name in GEMINI_MODELS:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={gemini_key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "temperature": 0.2
                }
            }
            with httpx.Client(timeout=12.0) as client:
                resp = client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        raw_text = candidates[0]["content"]["parts"][0]["text"].strip()
                        return json.loads(raw_text)
                else:
                    logger.warning(f"[Gemini RAG] {model_name} status {resp.status_code}")
        except Exception as e:
            logger.warning(f"[Gemini RAG] Model {model_name} exception: {e}")
            continue

    return None

def handle_followup_with_rag(
    transcript: str,
    active_flow: str,
    active_state: str,
    context_slots: Dict[str, Any],
    offered_options: List[Dict[str, Any]],
    recent_messages: List[Dict[str, str]],
    spoken_language: str = "en",
    app_language: str = "en",
    past_context: Optional[Dict[str, Any]] = None
) -> Optional[Dict[str, Any]]:
    """
    Answers questions about offered options (e.g., train timings, fares, durations),
    handles option selection, or recalls citizen facts from past sessions/bookings
    without resetting the booking/service flow.
    """
    if not offered_options and not context_slots and not past_context:
        return None

    # Context formatting for Gemini
    options_summary = json.dumps(offered_options, ensure_ascii=False, indent=2)
    slots_summary = json.dumps(context_slots, ensure_ascii=False)
    history_summary = "\n".join([f"{m.get('role', 'user')}: {m.get('text', '')}" for m in recent_messages[-10:]])

    past_summary = ""
    if past_context:
        past_bookings = past_context.get("past_bookings", [])
        past_facts = past_context.get("past_user_facts", [])
        past_items = []
        if past_bookings:
            past_items.append("Past Verified Bookings: " + json.dumps(past_bookings, ensure_ascii=False))
        if past_facts:
            facts_list = [f"[{f.get('timestamp', '')[:10]}] {f.get('role')}: {f.get('text')}" for f in past_facts[:6]]
            past_items.append("Past Conversations with User: " + " | ".join(facts_list))
        if past_items:
            past_summary = "\n".join(past_items)

    prompt = f"""You are TrueSeva's grounded Citizen Assistant.
A citizen is currently in an active flow: '{active_flow}', state: '{active_state}'.

[Current Session & Active State]
Context Slots: {slots_summary}
Available/Offered Options:
{options_summary}

Recent Conversation History:
{history_summary}

[Retrieved Past Context & User Records across Sessions]
{past_summary or "None available"}

Latest User Utterance: "{transcript}"
Target Spoken Language (for TTS voice): "{spoken_language}"
Target Screen Display Language (for UI text): "{app_language}"

Your task:
1. Determine if the user is:
   - "INFO_QUERY": Asking a question about the offered options (e.g., "tell me both train timings", "what is the fare?", "which one is faster?", "does it have AC?"), or asking about prior bookings.
   - "SELECT_OPTION": Choosing one of the offered options (e.g., "first one", "04:10 train", "night train", "Shatabdi", "Madurai Express").
   - "GENERAL_FOLLOWUP": Clarifying route, date, passengers, or asking how to proceed.
2. DO NOT reset the flow or ask where they want to travel from/to—they already searched for this route!
3. If "INFO_QUERY":
   - Provide a clear, accurate answer directly using the details from Offered Options or Retrieved Past Context.
   - For train timings, explicitly list the departure and arrival times of the offered trains.
   - Ask which one they would like to select.
   - Keep state in the current options step (e.g., "TRAIN_SHOW_OPTIONS").
4. If "SELECT_OPTION":
   - Identify the selected option index or name.
   - Construct ticket details.
   - Next state should be "TRAIN_CONFIRM_BOOKING" (or respective confirmation state).

Respond STRICTLY in JSON format:
{{
  "intent_type": "INFO_QUERY" or "SELECT_OPTION" or "GENERAL_FOLLOWUP",
  "display_text": "Answer rendered on screen in {app_language}. Formatted with bullet points if helpful.",
  "spoken_text": "Warm, natural audio text to be spoken aloud in {spoken_language} (2-3 sentences max).",
  "next_state": "{active_state if 'SHOW' in active_state or 'OPTIONS' in active_state else 'TRAIN_SHOW_OPTIONS'}",
  "selected_option_index": 0 or null,
  "selected_option_name": "Name of chosen train/bus/flight or null"
}}
"""

    gemini_resp = call_gemini_rag(prompt)
    if gemini_resp and "display_text" in gemini_resp and "spoken_text" in gemini_resp:
        return gemini_resp

    # Deterministic fallback if Gemini API is unavailable or offline
    lower_t = transcript.lower()
    if "time" in lower_t or "timing" in lower_t or "samay" in lower_t or "kab" in lower_t or "eppothu" in lower_t:
        lines = []
        speech_lines = []
        for i, opt in enumerate(offered_options[:3]):
            name = opt.get("name") or opt.get("train_name") or f"Option {i+1}"
            dep = opt.get("departure") or opt.get("time") or "Time on ticket"
            arr = opt.get("arrival") or ""
            fare = opt.get("fare") or opt.get("price") or ""
            info = f"• {name}: Departure at {dep}" + (f", Arrival at {arr}" if arr else "") + (f" ({fare})" if fare else "")
            lines.append(info)
            speech_lines.append(f"{name} leaves at {dep}")

        display_text = "Here are the timings for the available options:\n" + "\n".join(lines) + "\n\nWhich train would you like to book?"
        spoken_text = "Here are the timings: " + ". ".join(speech_lines) + ". Which one would you prefer?"
        return {
            "intent_type": "INFO_QUERY",
            "display_text": display_text,
            "spoken_text": spoken_text,
            "next_state": active_state,
            "selected_option_index": None,
            "selected_option_name": None
        }

    return None

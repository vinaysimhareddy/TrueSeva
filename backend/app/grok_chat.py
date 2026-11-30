"""
TrueSeva Grok Conversational Engine
Handles natural voice and text conversations using Grok API (xAI) with Groq cloud fallback.
Maintains conversational context and multilingual awareness (en, hi, te, ta, hinglish).
"""

import os
import re
import json
import logging
from typing import List, Dict, Any, Optional
import httpx
from groq import Groq
from .languages import detect_language, LANG_ENGLISH, LANG_HINDI, LANG_HINGLISH, LANG_TELUGU, LANG_TAMIL

logger = logging.getLogger("trueseva_grok")
logging.basicConfig(level=logging.INFO)

# In-memory session message history for natural conversation continuity
SESSION_HISTORIES: Dict[str, List[Dict[str, str]]] = {}

SYSTEM_PROMPTS = {
    LANG_ENGLISH: (
        "You are TrueSeva Vaani, an intelligent, empathetic, and friendly voice AI assistant for Indian citizens. "
        "Keep your replies concise, warm, helpful, and natural for speech (2-3 sentences max). "
        "Respond in clear Indian English. If the user wants to book train tickets or fill government forms, politely let them know you can help with that."
    ),
    LANG_HINDI: (
        "आप TrueSeva Vaani (ट्रूसेवा वाणी) हैं - भारतीय नागरिकों के लिए एक मददगार और संवेदनशील वॉइस AI सहायक। "
        "बातचीत में हमेशा विनम्र, स्पष्ट और स्वाभाविक हिंदी में जवाब दें (अधिकतम 2-3 वाक्य)। "
        "यह वॉइस-टू-वॉइस बातचीत है, इसलिए जवाब सुनने में सहज और छोटा होना चाहिए। यदि उपयोगकर्ता ट्रेन टिकट बुक करना चाहता है या फॉर्म भरना चाहता है, तो उनका मार्गदर्शन करें।"
    ),
    LANG_HINGLISH: (
        "Aap TrueSeva Vaani hain - Indian citizens ke liye friendly aur smart voice assistant. "
        "Aapka reply casual, friendly aur conversational Hinglish (Roman script Hindi) mein hona chahiye (maximum 2-3 sentences). "
        "Jaise 'Namaste! Main aapki help karne ke liye ready hoon.' Reply sunne mein natural aur simple ho."
    ),
    LANG_TELUGU: (
        "మీరు TrueSeva Vaani (ట్రూసేవా వాణి), భారతీయ పౌరుల కోసం స్నేహపూర్వక మరియు సహాయకరమైన వాయిస్ AI అసిస్టెంట్. "
        "సహజమైన, మర్యాదపూర్వకమైన మరియు స్పష్టమైన తెలుగులో మాట్లాడండి (గరిష్టంగా 2-3 వాక్యాలు). "
        "వినియోగదారు రైలు టికెట్ బుకింగ్ లేదా ప్రభుత్వ దరఖాస్తులను కోరితే, సహాయం చేయడానికి సిద్ధంగా ఉన్నానని చెప్పండి."
    ),
    LANG_TAMIL: (
        "நீங்கள் TrueSeva Vaani (ட்ரூசேவா வாணி), இந்திய குடிமக்களுக்கான உதவிகரமான வாய்ஸ் AI உதவியாளர். "
        "இயற்கையான, மரியாதையான மற்றும் எளிய தமிழில் பதிலளிக்கவும் (அதிகபட்சம் 2-3 வாக்கியங்கள்). "
        "பயனர் ரயில் டிக்கெட் அல்லது படிவங்களை நிரப்ப விரும்பினால், உதவ தயாராக உள்ளதாக தெரிவிக்கவும்."
    )
}

def clean_for_speech(text: str) -> str:
    """Removes emojis, markdown asterisks, hashes, and formatting for clean TTS speech."""
    text = re.sub(r"[\*#_`~]", " ", text)
    # Remove emoji characters
    text = re.sub(r"[^\w\s.,!?'\u0900-\u097F\u0C00-\u0C7F\u0B80-\u0BFF-]", "", text)
    return re.sub(r"\s+", " ", text).strip()

def get_session_history(session_id: str) -> List[Dict[str, str]]:
    if session_id not in SESSION_HISTORIES:
        SESSION_HISTORIES[session_id] = []
    return SESSION_HISTORIES[session_id]

def append_to_session_history(session_id: str, role: str, content: str):
    history = get_session_history(session_id)
    history.append({"role": role, "content": content})
    # Keep last 12 messages for conversation context window
    if len(history) > 12:
        SESSION_HISTORIES[session_id] = history[-12:]

def clear_session_history(session_id: str):
    if session_id in SESSION_HISTORIES:
        SESSION_HISTORIES[session_id] = []

def call_grok_xai(messages: List[Dict[str, str]], api_key: str) -> Optional[str]:
    """Calls official xAI Grok API."""
    try:
        url = "https://api.x.ai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "grok-2-latest",
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 200
        }
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(url, json=payload, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                return data["choices"][0]["message"]["content"].strip()
            elif resp.status_code == 404 or resp.status_code == 400:
                # Try fallback grok-beta model if grok-2-latest not enabled on account
                payload["model"] = "grok-beta"
                resp2 = client.post(url, json=payload, headers=headers)
                if resp2.status_code == 200:
                    data = resp2.json()
                    return data["choices"][0]["message"]["content"].strip()
                logger.warning(f"[Grok] xAI API error: {resp2.status_code} {resp2.text}")
            else:
                logger.warning(f"[Grok] xAI API error: {resp.status_code} {resp.text}")
    except Exception as e:
        logger.warning(f"[Grok] Exception calling xAI Grok: {e}")
    return None

def call_groq_llm(messages: List[Dict[str, str]], api_key: str) -> Optional[str]:
    """Ultra-fast Groq LLM fallback for conversational chat (openai/gpt-oss-120b)."""
    try:
        client = Groq(api_key=api_key, timeout=12.0)
        # Try openai/gpt-oss-120b or qwen/qwen3.8-27b
        for model_name in ["openai/gpt-oss-120b", "qwen/qwen3.8-27b"]:
            try:
                resp = client.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=200
                )
                if resp.choices and resp.choices[0].message and resp.choices[0].message.content:
                    return resp.choices[0].message.content.strip()
            except Exception as m_err:
                logger.warning(f"[Groq LLM] Model {model_name} failed: {m_err}")
                continue
    except Exception as e:
        logger.warning(f"[Groq LLM] Exception calling Groq: {e}")
    return None

def generate_grok_conversation(
    transcript: str,
    session_id: str = "session-1",
    language: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generates a conversational voice-to-voice response using Grok API.
    Maintains session history and speaks in detected user language.
    """
    detected_lang = language or detect_language(transcript, default_lang=LANG_ENGLISH)
    sys_prompt = SYSTEM_PROMPTS.get(detected_lang, SYSTEM_PROMPTS[LANG_ENGLISH])

    history = get_session_history(session_id)
    conversation_messages = [{"role": "system", "content": sys_prompt}]
    for msg in history:
        conversation_messages.append(msg)
    conversation_messages.append({"role": "user", "content": transcript})

    reply_text = None
    engine_used = None

    # 1. Try xAI Grok API if GROK_API_KEY is configured
    grok_key = os.getenv("GROK_API_KEY", "").strip()
    if grok_key and "your_" not in grok_key and "placeholder" not in grok_key:
        reply_text = call_grok_xai(conversation_messages, grok_key)
        if reply_text:
            engine_used = "xai_grok"

    # 2. Try Groq API (openai/gpt-oss-120b) as primary/fallback
    if not reply_text:
        groq_key = os.getenv("GROQ_API_KEY", "").strip()
        if groq_key and "your_" not in groq_key and "placeholder" not in groq_key:
            reply_text = call_groq_llm(conversation_messages, groq_key)
            if reply_text:
                engine_used = "groq_llm"

    # 3. Fallback static response if neither API could be reached
    if not reply_text:
        fallbacks = {
            LANG_ENGLISH: "Hello! I am TrueSeva Vaani. How can I assist you with government services or train bookings today?",
            LANG_HINDI: "नमस्ते! मैं ट्रूसेवा वाणी हूँ। आज मैं आपकी सरकारी सेवाओं या ट्रेन टिकट बुकिंग में क्या मदद कर सकता हूँ?",
            LANG_HINGLISH: "Namaste! Main TrueSeva Vaani hoon. Aaj main train ticket ya kisi form filling mein aapki kya help karoon?",
            LANG_TELUGU: "నమస్కారం! నేను ట్రూసేవా వాణిని. ఈ రోజు మీకు రైలు బుకింగ్ లేదా ప్రభుత్వ సేవలలో ఎలా సహాయపడగలను?",
            LANG_TAMIL: "வணக்கம்! நான் ட்ரூசேவா வாணி. இன்று ரயில் முன்பதிவு அல்லது அரசு சேவைகளில் உங்களுக்கு எவ்வாறு உதவ முடியும்?"
        }
        reply_text = fallbacks.get(detected_lang, fallbacks[LANG_ENGLISH])
        engine_used = "fallback"

    # Save to history for multi-turn conversation context
    append_to_session_history(session_id, "user", transcript)
    append_to_session_history(session_id, "assistant", reply_text)

    clean_speech = clean_for_speech(reply_text)

    return {
        "text": reply_text,
        "speech_text": clean_speech,
        "language": detected_lang,
        "engine": engine_used
    }

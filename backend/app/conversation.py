import re
import random
from typing import Dict, Any, Optional
from pydantic import BaseModel
from .database import save_application, save_job_application
from .grok_chat import generate_grok_conversation, clear_session_history
from .gemini_booking import search_trains_with_gemini, parse_booking_intent_with_gemini
from .real_trains import search_real_irctc_trains
from .resume_service import CITIZEN_JOB_LISTINGS
from .bill_service import detect_electricity_board, extract_consumer_number, lookup_electricity_bill, ELECTRICITY_BOARDS
from .ticket_service import search_tickets, search_buses_live, search_flights_live
from .languages import (
    detect_language,
    detect_language_switch,
    get_prompt,
    get_confirmation_prompt,
    get_reask_prompt,
    get_question_for_state,
    LANG_HINDI,
    LANG_ENGLISH,
    LANG_HINGLISH,
    LANG_TAMIL,
    LANG_TELUGU,
    LANGUAGE_META,
    TELUGU_LATIN_SIGS,
    TAMIL_LATIN_SIGS,
    HINGLISH_LATIN_SIGS
)
from .chat_persistence import (
    create_chat_session,
    get_chat_session,
    update_chat_session,
    save_chat_message,
    get_session_messages,
    retrieve_user_context_rag
)
from .conversation_rag import (
    handle_followup_with_rag,
    is_explicit_restart
)

class ChatRequest(BaseModel):
    session_id: Optional[str] = "session-1"
    user_id: Optional[str] = "anonymous"
    transcript: str
    current_state: Optional[str] = "INIT"
    collected_data: Optional[Dict[str, Any]] = None
    pending_value: Optional[str] = None
    form_type: Optional[str] = None
    language: Optional[str] = None
    app_language: Optional[str] = "en"

class ChatResponse(BaseModel):
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    recognized_intent: str
    next_state: str
    question_hindi: str
    question_english: str
    speech_text: str
    status: str
    collected_data: Dict[str, Any]
    pending_value: Optional[str] = None
    application_number: Optional[str] = None
    form_type: Optional[str] = None
    language: str = LANG_ENGLISH
    options_data: Optional[Dict[str, Any]] = None
    ticket_data: Optional[Dict[str, Any]] = None
    job_data: Optional[Dict[str, Any]] = None
    transcript: Optional[str] = None
    stt_engine: Optional[str] = None
    display_text: Optional[str] = None
    spoken_text: Optional[str] = None
    detected_language: Optional[str] = None

# Multilingual Keywords for Intents
BILL_KEYWORDS = [
    "electricity", "bijli", "bijlee", "current bill", "power bill", "light bill",
    "electric bill", "electricity bill", "bijli bill", "bill payment", "pay bill",
    "बिजली", "बिजली बिल", "करंट बिल", "लाइट बिल", "बिल भरना", "बिल भुगतान", "बिल",
    "மின் கட்டணம்", "மின்சாரம்", "மின்சார கட்டணம்", "பில்",
    "విద్యుత్", "విద్యుత్ బిల్లు", "కరెంట్ బిల్లు", "బిల్లు", "బిల్లు చెల్లింపు"
]

BUS_KEYWORDS = [
    "bus", "bus ticket", "volvo", "sleeper bus", "बस", "बस टिकट", "பஸ்", "பேருந்து", "బస్సు"
]

FLIGHT_KEYWORDS = [
    "flight", "plane", "airplane", "air ticket", "flight ticket", "हवाई", "हवाई जहाज", "फ्लाइट", "विमान",
    "விமானம்", "విమానం"
]

TICKET_KEYWORDS = [
    "ticket", "tickets", "booking", "book ticket", "travel ticket", "टिकट", "टिकट बुक",
    "டிக்கெட்", "టికెట్"
]

TRAIN_KEYWORDS = [
    "train", "rail", "railway", "irctc", "train ticket", "book train",
    "train ki ticket", "rail ticket", "gadi", "gaadi", "ट्रेन", "रेल", "रेलवे",
    "ரயில்", "ரயில் டிக்கெட்",
    "రైలు", "రైలు టికెట్"
]

CASTE_KEYWORDS = [
    "caste", "community certificate", "caste certificate", "jati", "jati praman",
    "jati praman patra", "jati certificate", "jaati", "kula", "kulam", "kula dharakhastu",
    "जाति", "जाति प्रमाण", "जाति प्रमाण पत्र", "சாதி", "சாதி சான்றிதழ்",
    "కుల", "కుల ధృవీకరణ", "కుల ధృవీకరణ పత్రం"
]

INCOME_KEYWORDS = [
    "income", "income certificate", "aay praman", "aay praman patra", "aaye",
    "kamai", "aay certificate", "आय प्रमाण", "आय प्रमाण पत्र", "आय",
    "வருமான", "வருமான சான்றிதழ்", "வருமானம்", "varumana", "varumanam",
    "ఆదాయ", "ఆదాయ ధృవీకరణ", "ఇన్కమ్", "aadhaya", "aadhayam"
]

EXAM_FORM_KEYWORDS = [
    "neet", "jee", "upsc", "form", "apply", "bharna", "exam", "pariksha", "admission",
    "entrance", "फॉर्म", "भरना", "नीट", "परीक्षा", "रजिस्ट्रेशन", "registration",
    "apply karna", "form bhar do", "form bharna chahta",
    "விண்ணப்பம்", "தேர்வு", "நீட்", "ஜேஇஇ",
    "దరఖాస్తు", "పరీక్ష", "నీట్", "జేఈఈ"
]

JOB_KEYWORDS = [
    "job", "jobs", "naukri", "naukar", "apply for job", "resume", "cv", "recruitment", "vacancy", "bharti",
    "काम", "नौकरी", "रोजगार", "बायोडाटा", "उद्यోగ", "ఉద్యోగం", "வேலை", "sahayak", "clerk", "data entry",
    "assistant", "dak sevak", "computer operator", "rozgar", "bhartiya", "apply job", "naukri chahiye",
    "job vacancy", "job application"
]

AFFIRMATIVE_WORDS = [
    "haan", "han", "ha", "yes", "yeah", "sahi", "sahi hai", "theek", "theek hai",
    "ok", "okay", "bilkul", "ji", "ji haan", "sure", "done", "confirm", "submit",
    "हाँ", "हा", "सही", "सही है", "ठीक", "ठीक है", "बिल्कुल", "जी", "जी हाँ", "सबमिट",
    "aama", "aamam", "seri", "seriya", "ஆம்", "சரி",
    "avunu", "sari", "avunandi", "అవును", "సరే"
]

NEGATIVE_OR_CORRECTION_WORDS = [
    "nahi", "nahin", "na", "no", "nope", "galat", "galat hai", "wrong", "incorrect",
    "badlo", "change", "change karo", "badal do", "sudhar", "sudhar karo", "dobara", "phir se", "fir se",
    "गलत", "गलत है", "नहीं", "ना", "सुधार", "बदलो", "बदल दो", "दोबारा", "फिर से",
    "illa", "illai", "thappu", "illai thappu", "thavaru", "thavarana", "இல்லை", "தவறு",
    "kadu", "ledu", "thappu", "sari cheyandi", "కాదు", "తప్పు", "లేదు"
]

CORRECTION_PREFIX_REGEX = re.compile(
    r"^(?:galat hai|galat|nahi|nahin|na|no|nope|wrong|incorrect|badlo|change karo|change|badal do|sudhar karo|sudhar|dobara|fir se|phir se|thappu|kadu|ledu|illai|illa|thavaru|సరిచేయండి|తప్పు|కాదు|இல்லை|தவறு|गलत है|गलत|नहीं|ना|बदलो|सुधार)\s*[,:-]?\s*",
    re.IGNORECASE
)

def extract_correction_value(text: str, field_type: str = "text") -> Optional[str]:
    cur = text.strip()
    while True:
        m = CORRECTION_PREFIX_REGEX.match(cur)
        if m:
            cur = cur[m.end():].strip()
        else:
            break
    if not cur:
        return None
    if is_correction_or_negative(cur):
        return None

    if field_type == "phone":
        digits = extract_phone(cur)
        return digits if len(digits) >= 5 else None
    elif field_type == "gender":
        return normalize_gender(cur)
    elif field_type == "category":
        return normalize_category(cur)
    elif field_type == "name":
        cleaned = clean_name(cur)
        return cleaned if cleaned else None
    else:
        return cur.strip()

    if field_type == "phone":
        digits = extract_phone(trimmed)
        return digits if len(digits) >= 5 else None
    elif field_type == "gender":
        return normalize_gender(trimmed)
    elif field_type == "category":
        return normalize_category(trimmed)
    elif field_type == "name":
        cleaned = clean_name(trimmed)
        return cleaned if cleaned else None
    else:
        return trimmed.strip()

CANCEL_WORDS = [
    "cancel", "cancel karo", "band karo", "radd", "radd karo", "band", "rok do",
    "कैंसिल", "रद्द", "रद्द करो", "बंद करो", "ரத்து", "రద్దు"
]

START_AGAIN_WORDS = [
    "start again", "shuru se", "shuru se shuru", "dobara shuru", "fir se shuru",
    "phir se shuru", "naya form", "reset", "restart", "शुरू से", "दोबारा शुरू", "नया फॉर्म",
    "மீண்டும்", "మొదటినుండి"
]

GO_BACK_WORDS = [
    "peechhe", "peeche", "peechhe jao", "peeche jao", "pichla", "pichla sawal",
    "wapas", "wapas jao", "back", "go back", "previous", "पीछे", "पीछे जाओ", "पिछला", "वापस",
    "பின்னே", "వెనుకకు"
]

PAUSE_WORDS = [
    "ruko", "ruk jao", "ek minute", "ek min", "wait", "hold", "pause", "रुको", "रुक जाओ", "एक मिनट",
    "நிறுத்துங்கள்", "ఆగండి"
]

REPEAT_WORDS = [
    "repeat", "kya bola", "dobara bolo", "phir se bolo", "fir se bolo", "samajh nahi aaya", "समझ नहीं आया",
    "மறுபடியும்", "మళ్ళీ"
]

def is_cancel_request(text: str) -> bool:
    cleaned = text.lower().strip()
    return any(w in cleaned for w in CANCEL_WORDS)

def is_start_again_request(text: str) -> bool:
    cleaned = text.lower().strip()
    return any(w in cleaned for w in START_AGAIN_WORDS)

def is_go_back_request(text: str) -> bool:
    cleaned = text.lower().strip()
    return any(w in cleaned for w in GO_BACK_WORDS)

def is_pause_request(text: str) -> bool:
    cleaned = text.lower().strip()
    return any(w in cleaned for w in PAUSE_WORDS)

def is_repeat_request(text: str) -> bool:
    cleaned = text.lower().strip()
    return any(w in cleaned for w in REPEAT_WORDS)

def is_correction_or_negative(text: str) -> bool:
    cleaned = text.lower().strip()
    return any(w in cleaned for w in NEGATIVE_OR_CORRECTION_WORDS)

def detect_form_intent(text: str) -> str:
    cleaned = text.lower().strip()
    if any(k in cleaned for k in BILL_KEYWORDS):
        return "ELECTRICITY_BILL"
    if any(k in cleaned for k in BUS_KEYWORDS):
        return "BUS_BOOKING"
    if any(k in cleaned for k in FLIGHT_KEYWORDS):
        return "FLIGHT_BOOKING"
    if any(k in cleaned for k in TRAIN_KEYWORDS):
        return "TRAIN_BOOKING"
    if any(k in cleaned for k in TICKET_KEYWORDS):
        return "TICKET_SELECT_MODE"
    if any(k in cleaned for k in JOB_KEYWORDS):
        return "JOB_APPLICATION"
    if any(k in cleaned for k in CASTE_KEYWORDS):
        return "CASTE_CERTIFICATE"
    if any(k in cleaned for k in INCOME_KEYWORDS):
        return "INCOME_CERTIFICATE"
    if any(k in cleaned for k in EXAM_FORM_KEYWORDS):
        return "NEET_APPLICATION"
    return "UNKNOWN"

def is_affirmative(text: str) -> bool:
    cleaned = text.lower().strip().replace(".", "").replace("!", "")
    words = cleaned.split()
    return any(w in AFFIRMATIVE_WORDS for w in words) or any(phrase in cleaned for phrase in ["sahi hai", "theek hai", "ji haan", "haan submit", "submit karo", "bilkul sahi", "aamam", "avunu"])

def clean_name(text: str) -> str:
    cleaned = re.sub(r"(?i)^(nahi|nahin|galat hai|change karo|mera naam|naam|my name is|i am|mai|main|shri|smt|peru|peyar)\s+", "", text.strip())
    cleaned = re.sub(r"(?i)\s+(hai|hoon|he|aagum|andi)$", "", cleaned)
    return cleaned.strip().title()

def normalize_gender(text: str) -> str:
    cleaned = text.lower().strip()
    if any(k in cleaned for k in ["female", "mahila", "aurat", "ladki", "பெண்", "స్త్రీ"]):
        return "Female (महिला / பெண் / స్త్రీ)"
    if any(k in cleaned for k in ["male", "purush", "aadmi", "ladka", "ஆண்", "పురుషుడు"]):
        return "Male (पुरुष / ஆண் / పురుషుడు)"
    if any(k in cleaned for k in ["other", "transgender", "anya", "மற்றவை", "ఇతర"]):
        return "Other (अन्य / பிற / ఇతరులు)"
    return text.title()

def normalize_category(text: str) -> str:
    cleaned = text.lower().strip()
    if "obc" in cleaned or "ओबीसी" in cleaned or "பிற்படுத்தப்பட்ட" in cleaned or "ఓబీసీ" in cleaned:
        return "OBC (अन्य पिछड़ा वर्ग)"
    if "ews" in cleaned or "ईडब्ल्यूएस" in cleaned or "பொருளாதார" in cleaned or "ఈడబ్ల్యూఎస్" in cleaned:
        return "EWS (आर्थिक रूप से कमज़ोर वर्ग)"
    if "sc" in cleaned or "एस सी" in cleaned:
        return "SC (अनुसूचित जाति)"
    if "st" in cleaned or "एस टी" in cleaned:
        return "ST (अनुसूचित जनजाति)"
    if "general" in cleaned or "samanya" in cleaned or "பொது" in cleaned or "జనరల్" in cleaned:
        return "General (सामान्य वर्ग)"
    return text.upper()

def extract_phone(text: str) -> str:
    digits = re.sub(r"\D", "", text)
    if digits:
        return digits
    return text.strip()

def _process_message_internal(request: ChatRequest) -> ChatResponse:
    state = request.current_state or "INIT"
    transcript = request.transcript.strip()
    data = dict(request.collected_data or {})
    pending = request.pending_value
    form_type = request.form_type or data.get("form_type")

    # Automatic Voice Language Detection:
    # Use request.language or previous conversation language as fallback, defaulting to English
    active_fallback = request.language or data.get("language") or LANG_ENGLISH
    detected_lang = detect_language(transcript, default_lang=active_fallback)

    has_native_script = bool(re.search(r"[\u0B80-\u0BFF\u0C00-\u0C7F\u0900-\u097F]", transcript))
    lower_words = re.findall(r"\w+", transcript.lower())
    has_indic_words = (
        any(w in TELUGU_LATIN_SIGS for w in lower_words) or
        any(w in TAMIL_LATIN_SIGS for w in lower_words) or
        any(w in HINGLISH_LATIN_SIGS for w in lower_words)
    )
    has_english_phrase = any(w in ["need", "want", "book", "ticket", "tomorrow", "travel", "please", "yes", "no", "form", "fill", "name"] for w in lower_words)

    if state == "INIT" or has_native_script or has_indic_words or has_english_phrase:
        current_lang = detected_lang
    else:
        current_lang = data.get("language") or request.language or detected_lang

    data["language"] = current_lang

    # Voice Command: Mid-Conversation Language Switch
    switched_lang = detect_language_switch(transcript)
    if switched_lang and switched_lang != current_lang:
        current_lang = switched_lang
        data["language"] = switched_lang
        q_text, q_speech, q_sub = get_question_for_state(state, form_type, pending, switched_lang)
        return ChatResponse(
            recognized_intent=form_type or "LANG_SWITCH",
            next_state=state,
            pending_value=pending,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="lang_switched",
            collected_data=data,
            form_type=form_type,
            language=switched_lang
        )

    # 1. Voice Command: Cancel
    if is_cancel_request(transcript) and state != "INIT":
        clear_session_history(request.session_id or "session-1")
        cancel_texts = {
            LANG_ENGLISH: ("Application has been cancelled. Whenever ready, tap the mic to speak.", "Application has been cancelled. Whenever ready, tap the mic to speak."),
            LANG_TAMIL: ("விண்ணப்பம் ரத்து செய்யப்பட்டது. தயாரானதும் மைக் தொடவும்.", "விண்ணப்பம் ரத்து செய்யப்பட்டது."),
            LANG_TELUGU: ("దరఖాస్తు రద్దు చేయబడింది. సిద్ధంగా ఉన్నప్పుడు మైక్ నొక్కండి.", "దరఖాస్తు రద్దు చేయబడింది."),
            LANG_HINGLISH: ("Application cancel ho gaya hai. Jab ready hon mic dabayein.", "आवेदन रद्द हो गया है। जब तैयार हों माइक दबाएं।"),
            LANG_HINDI: ("आवेदन रद्द कर दिया गया है। जब भी नया फॉर्म भरना हो, माइक दबाकर कहें।", "आवेदन रद्द कर दिया गया है। जब भी नया फॉर्म भरना हो, माइक दबाकर कहें।")
        }
        ctxt, cspeech = cancel_texts.get(current_lang, cancel_texts[LANG_ENGLISH])
        return ChatResponse(
            recognized_intent="CANCELLED",
            next_state="INIT",
            question_hindi=ctxt,
            question_english="Application has been cancelled. Whenever ready, tap the mic to speak.",
            speech_text=cspeech,
            status="cancelled",
            collected_data={},
            form_type=None,
            language=current_lang
        )

    # 2. Voice Command: Start Again
    if is_start_again_request(transcript) and state != "INIT":
        clear_session_history(request.session_id or "session-1")
        p = get_prompt("INIT_UNKNOWN", current_lang)
        return ChatResponse(
            recognized_intent="RESET",
            next_state="INIT",
            question_hindi=p["text"],
            question_english=p["sub"],
            speech_text=p["speech"],
            status="reset",
            collected_data={},
            form_type=None,
            language=current_lang
        )

    # 3. Voice Command: Pause
    if is_pause_request(transcript) and state != "INIT":
        pause_texts = {
            LANG_ENGLISH: ("Paused. Tap mic when ready to continue.", "Paused. Tap mic when ready."),
            LANG_TAMIL: ("செயல்முறை நிறுத்தப்பட்டது. தயாராக இருக்கும்போது மைக் தொடவும்.", "செயல்முறை நிறுத்தப்பட்டது."),
            LANG_TELUGU: ("ప్రక్రియ తాత్కాలికంగా నిలిపివేయబడింది. సిద్ధంగా ఉన్నప్పుడు మైక్ నొక్కండి.", "ప్రక్రియ నిలిపివేయబడింది."),
            LANG_HINGLISH: ("Process pause ho gayi hai. Jab ready hon mic dabayein.", "प्रक्रिया रुक गई है। जब तैयार हों माइक दबाएं।"),
            LANG_HINDI: ("ठीक है, हम रुक गए हैं। जब आप तैयार हों, माइक दबाकर बोलें।", "ठीक है, हम रुक गए हैं। जब आप तैयार हों, माइक दबाकर बोलें।")
        }
        ptxt, pspeech = pause_texts.get(current_lang, pause_texts[LANG_HINDI])
        return ChatResponse(
            recognized_intent=form_type or "APPLICATION",
            next_state=state,
            pending_value=pending,
            question_hindi=ptxt,
            question_english="Sure, taking a pause. Whenever ready, tap the mic.",
            speech_text=pspeech,
            status="paused",
            collected_data=data,
            form_type=form_type,
            language=current_lang
        )

    # STATE: INIT - Multilingual Intent Detection (Tickets, Electricity Bill, Documents)
    if state == "INIT":
        detected_form = detect_form_intent(transcript)

        if detected_form == "ELECTRICITY_BILL":
            data["form_type"] = "ELECTRICITY_BILL"
            board_code = detect_electricity_board(transcript)

            if board_code:
                board_info = ELECTRICITY_BOARDS[board_code]
                data["electricity_board"] = board_code
                data["board_name"] = board_info["name"]

                prompts = {
                    LANG_HINDI: f"{board_info['name']} के लिए कृपया अपना {board_info['digits']} अंकों का कंज्यूमर या सीए नंबर बताएं।",
                    LANG_ENGLISH: f"For {board_info['name']}, please provide your {board_info['digits']}-digit Consumer or CA Number.",
                    LANG_HINGLISH: f"{board_info['name']} ke liye apna {board_info['digits']} digit Consumer / CA Number batayein.",
                    LANG_TELUGU: f"{board_info['name']} కోసం దయచేసి మీ {board_info['digits']} అంకెల వినియోగదారు నంబర్ చెప్పండి.",
                    LANG_TAMIL: f"{board_info['name']} க்காக உங்கள் {board_info['digits']} இலக்க நுகர்வோர் எண்ணைக் கூறவும்."
                }
                reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
                return ChatResponse(
                    recognized_intent="ELECTRICITY_BILL",
                    next_state="BILL_COLLECTING_CONSUMER_NO",
                    question_hindi=reply,
                    question_english=f"Consumer / CA Number for {board_info['name']}?",
                    speech_text=reply,
                    status="collecting_ca",
                    collected_data=data,
                    form_type="ELECTRICITY_BILL",
                    language=current_lang
                )
            else:
                prompts = {
                    LANG_HINDI: "बिजली बिल भुगतान: आपका बिजली बोर्ड या राज्य कौन सा है? जैसे UPPCL (उत्तर प्रदेश), BESCOM (बैंगलोर), TSSPDCL (तेलंगाना), TANGEDCO (तमिलनाडु), या Tata Power।",
                    LANG_ENGLISH: "Electricity Bill Payment: Which State or Electricity Board? For example: UPPCL (Uttar Pradesh), BESCOM (Bangalore), TSSPDCL (Telangana), TANGEDCO (Tamil Nadu), or Tata Power.",
                    LANG_HINGLISH: "Electricity Bill: Aapka State ya Electricity Board kaunsa hai? Jaise UPPCL, BESCOM, TSSPDCL, ya Tata Power.",
                    LANG_TELUGU: "విద్యుత్ బిల్లు చెల్లింపు: మీ విద్యుత్ బోర్డు లేదా రాష్ట్రం ఏది? ఉదాహరణ: TSSPDCL (తెలంగాణ), BESCOM (బెంగళూరు), లేదా UPPCL.",
                    LANG_TAMIL: "மின் கட்டண சேவை: உங்கள் மின்சார வாரியம் எது? உதாரணம்: TANGEDCO (தமிழ்நாடு), BESCOM, அல்லது UPPCL."
                }
                reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
                return ChatResponse(
                    recognized_intent="ELECTRICITY_BILL",
                    next_state="BILL_COLLECTING_BOARD",
                    question_hindi=reply,
                    question_english="Which State or Electricity Board (DISCOM)?",
                    speech_text=reply,
                    status="collecting_board",
                    collected_data=data,
                    form_type="ELECTRICITY_BILL",
                    language=current_lang
                )

        elif detected_form == "TICKET_SELECT_MODE":
            data["form_type"] = "TICKET_BOOKING"
            prompts = {
                LANG_HINDI: "आप किस प्रकार की टिकट बुक करना चाहते हैं — बस (Bus), ट्रेन (Train), या फ्लाइट (Flight)?",
                LANG_ENGLISH: "Which ticket would you like to book — Bus, Train, or Flight?",
                LANG_HINGLISH: "Aap kaunsi ticket book karna chahte hain — Bus, Train, ya Flight?",
                LANG_TELUGU: "మీరు ఏ టికెట్ బుక్ చేయాలనుకుంటున్నారు — బస్సు (Bus), రైలు (Train), లేదా విమానం (Flight)?",
                LANG_TAMIL: "நீங்கள் எந்த டிக்கெட் முன்பதிவு செய்ய விரும்புகிறீர்கள் — பஸ் (Bus), ரயில் (Train), அல்லது விமானம் (Flight)?"
            }
            reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
            return ChatResponse(
                recognized_intent="TICKET_SELECT_MODE",
                next_state="TICKET_COLLECTING_MODE",
                question_hindi=reply,
                question_english="Which mode of transport? Bus, Train, or Flight?",
                speech_text=reply,
                status="select_mode",
                collected_data=data,
                form_type="TICKET_BOOKING",
                language=current_lang
            )

        elif detected_form in ["BUS_BOOKING", "FLIGHT_BOOKING"]:
            mode = "BUS" if detected_form == "BUS_BOOKING" else "FLIGHT"
            data["travel_mode"] = mode
            data["form_type"] = f"{mode}_TICKET"
            parsed_travel = parse_booking_intent_with_gemini(transcript, current_lang)
            origin = parsed_travel.get("origin")
            dest = parsed_travel.get("destination")
            if origin and dest:
                route = parsed_travel.get("route") or f"{origin} → {dest}"
                date = parsed_travel.get("date") or "Tomorrow"
                data["route"] = route
                data["travel_date"] = date

                results = search_tickets(mode, origin, dest, date, current_lang)
                rec = results.get("recommended_ticket", {})
                data["ticket_preview"] = rec

                return ChatResponse(
                    recognized_intent=f"{mode}_BOOKING",
                    next_state="TICKET_CONFIRM_BOOKING",
                    question_hindi=results.get("speech_reply"),
                    question_english=results.get("speech_reply"),
                    speech_text=results.get("clean_speech"),
                    status="options",
                    collected_data=data,
                    form_type=f"{mode}_TICKET",
                    language=current_lang,
                    options_data=results,
                    ticket_data=rec
                )

            prompts = {
                LANG_HINDI: f"{'बस' if mode == 'BUS' else 'फ्लाइट'} टिकट के लिए: आप कहाँ से कहाँ तक यात्रा करना चाहते हैं? (जैसे: नई दिल्ली से जयपुर)",
                LANG_ENGLISH: f"For {mode.title()} booking: Where from and where to would you like to travel? (e.g., Delhi to Jaipur)",
                LANG_HINGLISH: f"{mode.title()} ticket ke liye: Aap kahan se kahan tak travel karna chahte hain? (e.g., Delhi to Jaipur)",
                LANG_TELUGU: f"{mode.title()} టికెట్ కోసం: మీరు ఎక్కడి నుండి ఎక్కడికి ప్రయాణించాలనుకుంటున్నారు? (ఉదా: హైదరాబాద్ నుండి విజయవాడ)",
                LANG_TAMIL: f"{mode.title()} முன்பதிவுக்காக: நீங்கள் எங்கிருந்து எங்கு செல்ல விரும்புகிறீர்கள்? (உதாரணம்: சென்னை முதல் மதுரை)"
            }
            reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
            return ChatResponse(
                recognized_intent=f"{mode}_BOOKING",
                next_state="TICKET_COLLECTING_ROUTE",
                question_hindi=reply,
                question_english=f"Where from and where to? (e.g., Delhi to Jaipur)",
                speech_text=reply,
                status="collecting_route",
                collected_data=data,
                form_type=f"{mode}_TICKET",
                language=current_lang
            )

        elif detected_form == "TRAIN_BOOKING":
            data["form_type"] = "TRAIN_TICKET"
            parsed_travel = parse_booking_intent_with_gemini(transcript, current_lang)
            origin = parsed_travel.get("origin")
            dest = parsed_travel.get("destination")
            if origin and dest:
                route = parsed_travel.get("route") or f"{origin} → {dest}"
                date = parsed_travel.get("date") or "Tomorrow"
                data["route"] = route
                data["travel_date"] = date
                data["seat_preference"] = parsed_travel.get("preference") or "Window Seat"

                # Step 1: Real Train Search via Live RapidAPI IRCTC
                real_search = search_real_irctc_trains(origin, dest, date, current_lang)
                data["ticket_preview"] = real_search.get("recommended_ticket")

                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_SHOW_OPTIONS",
                    question_hindi=real_search.get("speech_reply"),
                    question_english=real_search.get("speech_reply"),
                    speech_text=real_search.get("clean_speech"),
                    status="options",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang,
                    options_data=real_search,
                    ticket_data=real_search.get("recommended_ticket")
                )

            p = get_prompt("TRAIN_START", current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_COLLECTING_ROUTE",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )
        elif detected_form == "JOB_APPLICATION":
            data["form_type"] = "JOB_APPLICATION"

            lower_t = transcript.lower()
            selected_job = CITIZEN_JOB_LISTINGS[0]
            if "railway" in lower_t or "clerk" in lower_t or "data entry" in lower_t or "रेलवे" in lower_t:
                selected_job = CITIZEN_JOB_LISTINGS[1]
            elif "dak" in lower_t or "post" in lower_t or "gds" in lower_t or "डाक" in lower_t:
                selected_job = CITIZEN_JOB_LISTINGS[2]
            elif "csc" in lower_t or "operator" in lower_t or "सीएससी" in lower_t:
                selected_job = CITIZEN_JOB_LISTINGS[3]

            data["job_id"] = selected_job["id"]
            data["job_title"] = selected_job["title"]
            data["department"] = selected_job["department"]

            salary = selected_job["salary"]

            if current_lang == LANG_HINDI:
                text_msg = (
                    f"नौकरी के लिए आवेदन: {selected_job['title']}\n"
                    f"• विभाग: {selected_job['department']}\n"
                    f"• वेतन: {salary}\n"
                    f"• पद संख्या: {selected_job['openings']} पद\n\n"
                    f"क्या आप {selected_job['title']} के लिए आवेदन जमा करना चाहते हैं? बोलिए 'हाँ सबमिट करो' या अपना बायोडाटा (Resume PDF) अपलोड करें।"
                )
                speech_msg = (
                    f"नौकरी के लिए आवेदन: {selected_job['title']}। वेतन है {salary}। "
                    f"क्या मैं आपका आवेदन सबमिट कर दूँ? बोलिए हाँ सबमिट करें।"
                )
            elif current_lang == LANG_TELUGU:
                text_msg = (
                    f"ఉద్యోగ దరఖాస్తు: {selected_job['title']}\n"
                    f"• విభాగం: {selected_job['department']}\n"
                    f"• జీతం: {salary}\n\n"
                    f"దరఖాస్తును సమర్పించడానికి 'అవును సమర్పించు' అని చెప్పండి లేదా రెజ్యూమ్‌ను అప్‌లోడ్ చేయండి."
                )
                speech_msg = f"{selected_job['title']} ఉద్యోగానికి దరఖాస్తు చేయాలనుకుంటున్నారా? అవును అని చెప్పండి."
            else:
                text_msg = (
                    f"Job Application: {selected_job['title']}\n"
                    f"• Department: {selected_job['department']}\n"
                    f"• Salary: {salary}\n"
                    f"• Openings: {selected_job['openings']} positions\n\n"
                    f"Would you like to submit your application for {selected_job['title']}? Say 'Yes submit' or upload your resume PDF."
                )
                speech_msg = (
                    f"Job Application: {selected_job['title']}. Salary is {salary}. "
                    f"Would you like to submit your application? Say 'Yes submit'."
                )

            return ChatResponse(
                recognized_intent="JOB_APPLICATION",
                next_state="JOB_CONFIRM_SUBMISSION",
                question_hindi=text_msg,
                question_english=text_msg,
                speech_text=speech_msg,
                status="job_preview",
                collected_data=data,
                form_type="JOB_APPLICATION",
                language=current_lang,
                job_data=selected_job
            )
        if detected_form == "CASTE_CERTIFICATE":
            data["form_type"] = "CASTE_CERTIFICATE"
            p = get_prompt("CAS_START", current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_COLLECTING_NAME",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )
        elif detected_form == "INCOME_CERTIFICATE":
            data["form_type"] = "INCOME_CERTIFICATE"
            p = get_prompt("INC_START", current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_COLLECTING_NAME",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )
        elif detected_form == "NEET_APPLICATION":
            data["form_type"] = "NEET_2026"
            p = get_prompt("NEET_START", current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="COLLECTING_NAME",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )
        else:
            # Step 3: Use Grok API for normal conversational chat & voice-to-voice
            grok_resp = generate_grok_conversation(
                transcript=transcript,
                session_id=request.session_id or "session-1",
                language=current_lang
            )
            return ChatResponse(
                recognized_intent="CONVERSATION",
                next_state="INIT",
                question_hindi=grok_resp["text"],
                question_english=grok_resp["text"],
                speech_text=grok_resp["speech_text"],
                status="conversation",
                collected_data=data,
                language=grok_resp["language"]
            )


    # ==========================================
    # FLOW: MULTI-MODAL TICKET BOOKING (BUS / FLIGHT / TRAIN)
    # ==========================================
    if state == "TICKET_COLLECTING_MODE":
        t_low = transcript.lower()
        if any(k in t_low for k in BUS_KEYWORDS) or "bus" in t_low or "बस" in t_low or "బస్సు" in t_low:
            mode = "BUS"
        elif any(k in t_low for k in FLIGHT_KEYWORDS) or "flight" in t_low or "plane" in t_low or "फ्लाइट" in t_low or "हवाई" in t_low:
            mode = "FLIGHT"
        else:
            mode = "TRAIN"

        data["travel_mode"] = mode
        data["form_type"] = f"{mode}_TICKET"

        prompts = {
            LANG_HINDI: f"{'बस' if mode == 'BUS' else 'फ्लाइट' if mode == 'FLIGHT' else 'ट्रेन'} टिकट के लिए: आप कहाँ से कहाँ तक यात्रा करना चाहते हैं? (जैसे: नई दिल्ली से जयपुर)",
            LANG_ENGLISH: f"For {mode.title()} booking: Where from and where to would you like to travel? (e.g., Delhi to Jaipur)",
            LANG_HINGLISH: f"{mode.title()} ticket ke liye: Aap kahan se kahan tak travel karna chahte hain? (e.g., Delhi to Jaipur)",
            LANG_TELUGU: f"{mode.title()} టికెట్ కోసం: మీరు ఎక్కడి నుండి ఎక్కడికి ప్రయాణించాలనుకుంటున్నారు? (ఉదా: హైదరాబాద్ నుండి విజయవాడ)",
            LANG_TAMIL: f"{mode.title()} முன்பதிவுக்காக: நீங்கள் எங்கிருந்து எங்கு செல்ல விரும்புகிறீர்கள்? (உதாரணம்: சென்னை முதல் மதுரை)"
        }
        reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
        return ChatResponse(
            recognized_intent=f"{mode}_BOOKING",
            next_state="TICKET_COLLECTING_ROUTE",
            question_hindi=reply,
            question_english=f"Where from and where to? (e.g., Delhi to Jaipur)",
            speech_text=reply,
            status="collecting_route",
            collected_data=data,
            form_type=f"{mode}_TICKET",
            language=current_lang
        )

    if state == "TICKET_COLLECTING_ROUTE":
        parsed = parse_booking_intent_with_gemini(transcript, current_lang)
        origin = parsed.get("origin") or (transcript.split("to")[0].strip() if "to" in transcript else "Delhi")
        dest = parsed.get("destination") or (transcript.split("to")[-1].strip() if "to" in transcript else "Jaipur")
        route = f"{origin.title()} → {dest.title()}"
        data["route"] = route
        data["origin"] = origin
        data["destination"] = dest
        mode = data.get("travel_mode", "TRAIN")

        prompts = {
            LANG_HINDI: f"{route} के लिए यात्रा किस तारीख को करनी है? जैसे 'कल' या '15 दिसंबर' बोलें।",
            LANG_ENGLISH: f"On which date would you like to travel for {route}? (e.g., 'Tomorrow' or '15 Dec')",
            LANG_HINGLISH: f"{route} ke liye travel kis date ko karna hai? Jaise 'Kal' ya '15 Dec'.",
            LANG_TELUGU: f"{route} కొరకు ప్రయాణం ఏ తేదీన చేయాలనుకుంటున్నారు? (ఉదాహరణ: రేపు లేదా 15 డిసెంబర్)",
            LANG_TAMIL: f"{route} க்காக பயணம் எந்த தேதியில் செய்ய வேண்டும்? (உதாரணம்: நாளை அல்லது 15 டிசம்பர்)"
        }
        reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
        return ChatResponse(
            recognized_intent=f"{mode}_BOOKING",
            next_state="TICKET_COLLECTING_DATE",
            question_hindi=reply,
            question_english=f"Travel date for {route}?",
            speech_text=reply,
            status="collecting_date",
            collected_data=data,
            form_type=data.get("form_type", f"{mode}_TICKET"),
            language=current_lang
        )

    if state == "TICKET_COLLECTING_DATE":
        date = transcript.strip() or "Tomorrow"
        data["travel_date"] = date
        mode = data.get("travel_mode", "TRAIN")
        origin = data.get("origin", "Delhi")
        dest = data.get("destination", "Jaipur")

        results = search_tickets(mode, origin, dest, date, current_lang)
        rec = results.get("recommended_ticket", {})
        data["ticket_preview"] = rec

        return ChatResponse(
            recognized_intent=f"{mode}_BOOKING",
            next_state="TICKET_CONFIRM_BOOKING",
            question_hindi=results.get("speech_reply"),
            question_english=results.get("speech_reply"),
            speech_text=results.get("clean_speech"),
            status="options",
            collected_data=data,
            form_type=data.get("form_type", f"{mode}_TICKET"),
            language=current_lang,
            options_data=results,
            ticket_data=rec
        )

    if state == "TICKET_CONFIRM_BOOKING":
        mode = data.get("travel_mode", "TRAIN")
        ticket = data.get("ticket_preview", {})
        fare = ticket.get("fare", "₹850")

        if is_affirmative(transcript):
            prompts = {
                LANG_HINDI: f"रेज़रपे चेकआउट खोला जा रहा है। टिकट बुक करने के लिए कृपया {fare} का भुगतान पूरा करें।",
                LANG_ENGLISH: f"Opening Razorpay Checkout. Please complete the payment of {fare} to confirm your {mode.lower()} ticket.",
                LANG_HINGLISH: f"Razorpay checkout open ho raha hai. Ticket confirm karne ke liye {fare} pay karein.",
                LANG_TELUGU: f"రేజర్‌పే చెల్లింపు ప్రారంభమవుతోంది. టికెట్ కోసం {fare} చెల్లించండి.",
                LANG_TAMIL: f"ரேஸர்பே பக்கம் திறக்கப்படுகிறது. உங்கள் டிக்கெட்டை உறுதிப்படுத்த {fare} செலுத்தவும்."
            }
            reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
            ticket["status"] = "PENDING_PAYMENT"
            data["ticket_preview"] = ticket
            return ChatResponse(
                recognized_intent=f"{mode}_BOOKING",
                next_state="TICKET_CONFIRM_BOOKING",
                question_hindi=reply,
                question_english=f"Opening Razorpay Checkout for {fare}...",
                speech_text=reply,
                status="ready_to_pay",
                collected_data=data,
                form_type=data.get("form_type", f"{mode}_TICKET"),
                language=current_lang,
                ticket_data=ticket
            )

    # ==========================================
    # FLOW: ELECTRICITY BILL PAYMENT (बिजली बिल भुगतान)
    # ==========================================
    if state == "BILL_COLLECTING_BOARD":
        board_code = detect_electricity_board(transcript) or "UPPCL"
        board_info = ELECTRICITY_BOARDS.get(board_code, ELECTRICITY_BOARDS["UPPCL"])
        data["electricity_board"] = board_code
        data["board_name"] = board_info["name"]

        # If user also provided consumer number in this turn:
        ca_num = extract_consumer_number(transcript)
        if ca_num:
            data["consumer_number"] = ca_num
            user_name = data.get("full_name")
            bill_record = lookup_electricity_bill(board_code, ca_num, user_name)
            data["bill_info"] = bill_record
            data["bill_amount"] = bill_record["bill_amount"]

            bill_ticket = {
                "from_to": bill_record["board_name"],
                "train_name": f"Consumer #{ca_num} • {bill_record['consumer_name']}",
                "departure": f"Due Date: {bill_record['due_date']} • {bill_record['units']}",
                "seat": f"Month: {bill_record['bill_month']}",
                "fare": f"₹{bill_record['bill_amount']}",
                "fare_numeric": bill_record["bill_amount"],
                "status": "UNPAID",
                "form_type": "ELECTRICITY_BILL",
                "board_name": bill_record["board_name"],
                "consumer_number": ca_num
            }
            data["ticket_preview"] = bill_ticket

            prompts = {
                LANG_HINDI: f"आपके {bill_record['board_name']} का बिल प्राप्त हुआ है। देय राशि: ₹{bill_record['bill_amount']}, अंतिम तिथि: {bill_record['due_date']}। क्या आप अभी Razorpay द्वारा भुगतान करना चाहते हैं? बोलिए 'हाँ' या नीचे दिए गए बटन पर क्लिक करें।",
                LANG_ENGLISH: f"Fetched your {bill_record['board_name']} bill. Amount: ₹{bill_record['bill_amount']}, Due Date: {bill_record['due_date']}. Would you like to pay now via Razorpay? Say 'Yes' or click Pay below.",
                LANG_HINGLISH: f"Aapka {bill_record['board_name']} ka bill mil gaya hai: ₹{bill_record['bill_amount']}, due date: {bill_record['due_date']}. Pay karne ke liye 'Haan' bolein ya button dabayein.",
                LANG_TELUGU: f"మీ {bill_record['board_name']} బిల్లు లభించింది: ₹{bill_record['bill_amount']}, గడువు: {bill_record['due_date']}. చెల్లించడానికి 'అవును' అనండి లేదా బటన్ నొక్కండి.",
                LANG_TAMIL: f"உங்கள் {bill_record['board_name']} பில் தொகை: ₹{bill_record['bill_amount']}, கடைசி நாள்: {bill_record['due_date']}. செலுத்த 'சரி' என்று கூறவும்."
            }
            reply = prompts.get(current_lang, prompts[LANG_ENGLISH])

            return ChatResponse(
                recognized_intent="ELECTRICITY_BILL",
                next_state="BILL_CONFIRM_PAYMENT",
                question_hindi=reply,
                question_english=f"Bill: ₹{bill_record['bill_amount']} for Consumer #{ca_num}. Say 'Yes' to pay.",
                speech_text=reply,
                status="bill_preview",
                collected_data=data,
                form_type="ELECTRICITY_BILL",
                language=current_lang,
                ticket_data=bill_ticket
            )

        prompts = {
            LANG_HINDI: f"धन्यवाद! {board_info['name']} के लिए अपना {board_info['digits']} अंकों का कंज्यूमर या सीए नंबर बताएं।",
            LANG_ENGLISH: f"Thank you! Please provide your {board_info['digits']}-digit Consumer or CA Number for {board_info['name']}.",
            LANG_HINGLISH: f"{board_info['name']} ke liye apna Consumer / CA Number batayein.",
            LANG_TELUGU: f"ధన్యవాదాలు! {board_info['name']} కోసం మీ కస్టమర్ నంబర్ చెప్పండి.",
            LANG_TAMIL: f"நன்றி! {board_info['name']} க்காக உங்கள் மின் இணைப்பு எண்ணைக் கூறவும்."
        }
        reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
        return ChatResponse(
            recognized_intent="ELECTRICITY_BILL",
            next_state="BILL_COLLECTING_CONSUMER_NO",
            question_hindi=reply,
            question_english=f"Enter Consumer / CA Number for {board_info['name']}",
            speech_text=reply,
            status="collecting_ca",
            collected_data=data,
            form_type="ELECTRICITY_BILL",
            language=current_lang
        )

    if state == "BILL_COLLECTING_CONSUMER_NO":
        ca_num = extract_consumer_number(transcript)
        if not ca_num:
            prompts = {
                LANG_HINDI: "कृपया अपना सही कंज्यूमर नंबर (6 से 12 अंक) बताएं या लिखें।",
                LANG_ENGLISH: "Please provide a valid Consumer / CA Number with 6 to 12 digits.",
                LANG_HINGLISH: "Kripya sahi Consumer / CA number batayein (6-12 digits).",
                LANG_TELUGU: "దయచేసి సరైన కన్స్యూమర్ నంబర్ చెప్పండి.",
                LANG_TAMIL: "சரியான மின் இணைப்பு எண்ணைக் கூறவும்."
            }
            reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
            return ChatResponse(
                recognized_intent="ELECTRICITY_BILL",
                next_state="BILL_COLLECTING_CONSUMER_NO",
                question_hindi=reply,
                question_english="Please enter a valid Consumer Number (6-12 digits).",
                speech_text=reply,
                status="reask",
                collected_data=data,
                form_type="ELECTRICITY_BILL",
                language=current_lang
            )

        board_code = data.get("electricity_board", "UPPCL")
        user_name = data.get("full_name")
        bill_record = lookup_electricity_bill(board_code, ca_num, user_name)

        data["consumer_number"] = ca_num
        data["bill_info"] = bill_record
        data["bill_amount"] = bill_record["bill_amount"]

        bill_ticket = {
            "from_to": bill_record["board_name"],
            "train_name": f"Consumer #{ca_num} • {bill_record['consumer_name']}",
            "departure": f"Due Date: {bill_record['due_date']} • {bill_record['units']}",
            "seat": f"Month: {bill_record['bill_month']}",
            "fare": f"₹{bill_record['bill_amount']}",
            "fare_numeric": bill_record["bill_amount"],
            "status": "UNPAID",
            "form_type": "ELECTRICITY_BILL",
            "board_name": bill_record["board_name"],
            "consumer_number": ca_num
        }
        data["ticket_preview"] = bill_ticket

        prompts = {
            LANG_HINDI: f"आपके {bill_record['board_name']} का बिल प्राप्त हुआ है। देय राशि: ₹{bill_record['bill_amount']}, अंतिम तिथि: {bill_record['due_date']}। क्या आप अभी Razorpay द्वारा भुगतान करना चाहते हैं? बोलिए 'हाँ' या नीचे दिए गए बटन पर क्लिक करें।",
            LANG_ENGLISH: f"Fetched your {bill_record['board_name']} bill. Amount: ₹{bill_record['bill_amount']}, Due Date: {bill_record['due_date']}. Would you like to pay now via Razorpay? Say 'Yes' or click Pay below.",
            LANG_HINGLISH: f"Aapka {bill_record['board_name']} ka bill mil gaya hai: ₹{bill_record['bill_amount']}, due date: {bill_record['due_date']}. Pay karne ke liye 'Haan' bolein ya button dabayein.",
            LANG_TELUGU: f"మీ {bill_record['board_name']} బిల్లు లభించింది: ₹{bill_record['bill_amount']}, గడువు: {bill_record['due_date']}. చెల్లించడానికి 'అవును' అనండి లేదా బటన్ నొక్కండి.",
            LANG_TAMIL: f"உங்கள் {bill_record['board_name']} பில் தொகை: ₹{bill_record['bill_amount']}, கடைசி நாள்: {bill_record['due_date']}. செலுத்த 'சரி' என்று கூறவும்."
        }
        reply = prompts.get(current_lang, prompts[LANG_ENGLISH])

        return ChatResponse(
            recognized_intent="ELECTRICITY_BILL",
            next_state="BILL_CONFIRM_PAYMENT",
            question_hindi=reply,
            question_english=f"Bill: ₹{bill_record['bill_amount']} for Consumer #{ca_num}. Say 'Yes' to pay.",
            speech_text=reply,
            status="bill_preview",
            collected_data=data,
            form_type="ELECTRICITY_BILL",
            language=current_lang,
            ticket_data=bill_ticket
        )

    if state == "BILL_CONFIRM_PAYMENT":
        if is_affirmative(transcript):
            bill_info = data.get("bill_info", {})
            amt = bill_info.get("bill_amount", 1280)
            prompts = {
                LANG_HINDI: f"रेज़रपे पेमेंट चेकआउट शुरू किया जा रहा है। कृपया ₹{amt} का भुगतान पूरा करें।",
                LANG_ENGLISH: f"Opening Razorpay Payment Checkout for ₹{amt}. Please complete payment to receive your receipt.",
                LANG_HINGLISH: f"Razorpay payment start ho raha hai ₹{amt} ke liye. Please payment complete karein.",
                LANG_TELUGU: f"₹{amt} కొరకు రేజర్‌పే చెల్లింపు ప్రారంభించబడుతోంది. దయచేసి చెల్లింపు పూర్తి చేయండి.",
                LANG_TAMIL: f"₹{amt} க்கான ரேஸர்பே கட்டணப் பக்கம் திறக்கப்படுகிறது. கட்டணத்தை முடிக்கவும்."
            }
            reply = prompts.get(current_lang, prompts[LANG_ENGLISH])
            return ChatResponse(
                recognized_intent="ELECTRICITY_BILL",
                next_state="BILL_CONFIRM_PAYMENT",
                question_hindi=reply,
                question_english=f"Opening Razorpay for ₹{amt}...",
                speech_text=reply,
                status="ready_to_pay",
                collected_data=data,
                form_type="ELECTRICITY_BILL",
                language=current_lang,
                ticket_data=data.get("ticket_preview")
            )

    # ==========================================
    # FLOW 0: TRAIN TICKET BOOKING (ट्रेन टिकट बुकिंग)
    # ==========================================
    if state == "TRAIN_COLLECTING_ROUTE":
        route_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("route", route_val, current_lang)
        return ChatResponse(
            recognized_intent="TRAIN_BOOKING",
            next_state="TRAIN_CONFIRM_ROUTE",
            pending_value=route_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="TRAIN_TICKET",
            language=current_lang
        )

    if state == "TRAIN_CONFIRM_ROUTE":
        if is_affirmative(transcript):
            data["route"] = pending
            p = get_prompt("TRAIN_DATE", current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_COLLECTING_DATE",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("route", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_CONFIRM_ROUTE",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("route", current_lang)
                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_COLLECTING_ROUTE",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang
                )
        else:
            route_val = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("route", route_val, current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_CONFIRM_ROUTE",
                pending_value=route_val,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )

    if state == "TRAIN_COLLECTING_DATE":
        date_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("travel_date", date_val, current_lang)
        return ChatResponse(
            recognized_intent="TRAIN_BOOKING",
            next_state="TRAIN_CONFIRM_DATE",
            pending_value=date_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="TRAIN_TICKET",
            language=current_lang
        )

    if state == "TRAIN_CONFIRM_DATE":
        if is_affirmative(transcript):
            data["travel_date"] = pending
            p = get_prompt("TRAIN_PASSENGERS", current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_COLLECTING_PASSENGERS",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("travel_date", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_CONFIRM_DATE",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("travel_date", current_lang)
                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_COLLECTING_DATE",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang
                )
        else:
            date_val = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("travel_date", date_val, current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_CONFIRM_DATE",
                pending_value=date_val,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )

    if state == "TRAIN_COLLECTING_PASSENGERS":
        pass_val = transcript.strip()
        q_text, q_speech, q_sub = get_confirmation_prompt("passengers", pass_val, current_lang)
        return ChatResponse(
            recognized_intent="TRAIN_BOOKING",
            next_state="TRAIN_CONFIRM_PASSENGERS",
            pending_value=pass_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="TRAIN_TICKET",
            language=current_lang
        )

    if state == "TRAIN_CONFIRM_PASSENGERS":
        if is_affirmative(transcript):
            data["passengers"] = pending
            p = get_prompt("TRAIN_CLASS", current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_COLLECTING_CLASS",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("passengers", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_CONFIRM_PASSENGERS",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("passengers", current_lang)
                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_COLLECTING_PASSENGERS",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang
                )
        else:
            pass_val = transcript.strip()
            q_text, q_speech, q_sub = get_confirmation_prompt("passengers", pass_val, current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_CONFIRM_PASSENGERS",
                pending_value=pass_val,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )

    if state == "TRAIN_COLLECTING_CLASS":
        class_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("class_type", class_val, current_lang)
        return ChatResponse(
            recognized_intent="TRAIN_BOOKING",
            next_state="TRAIN_CONFIRM_CLASS",
            pending_value=class_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="TRAIN_TICKET",
            language=current_lang
        )

    if state == "TRAIN_CONFIRM_CLASS":
        if is_affirmative(transcript):
            data["class_type"] = pending
            p = get_prompt("TRAIN_PREFERENCE", current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_COLLECTING_PREFERENCE",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("class_type", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_CONFIRM_CLASS",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("class_type", current_lang)
                return ChatResponse(
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_COLLECTING_CLASS",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=current_lang
                )
        else:
            class_val = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("class_type", class_val, current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_CONFIRM_CLASS",
                pending_value=class_val,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )

    if state == "TRAIN_COLLECTING_PREFERENCE":
        pref_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("seat_preference", pref_val, current_lang)
        return ChatResponse(
            recognized_intent="TRAIN_BOOKING",
            next_state="TRAIN_CONFIRM_PREFERENCE",
            pending_value=pref_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="TRAIN_TICKET",
            language=current_lang
        )

    if state == "TRAIN_CONFIRM_PREFERENCE":
        if is_affirmative(transcript):
            data["seat_preference"] = pending
            route = data.get("route", "New Delhi → Jaipur")
            date = data.get("travel_date", "Tomorrow")

            # Step 1: Real Train Search via Live RapidAPI IRCTC
            origin = "Delhi"
            dest = "Jaipur"
            if "→" in route:
                parts = route.split("→")
                origin = parts[0].strip()
                dest = parts[1].strip()
            elif " to " in route.lower():
                parts = re.split(r"\s+to\s+", route, flags=re.I)
                origin = parts[0].strip()
                dest = parts[1].strip()
            elif " se " in route.lower():
                parts = re.split(r"\s+se\s+", route, flags=re.I)
                origin = parts[0].strip()
                dest = parts[1].strip()

            real_search = search_real_irctc_trains(origin, dest, date, current_lang)
            data["ticket_preview"] = real_search.get("recommended_ticket")

            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_SHOW_OPTIONS",
                question_hindi=real_search.get("speech_reply"),
                question_english=real_search.get("speech_reply"),
                speech_text=real_search.get("clean_speech"),
                status="options",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang,
                options_data=real_search,
                ticket_data=real_search.get("recommended_ticket")
            )
        else:
            pref_val = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("seat_preference", pref_val, current_lang)
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_CONFIRM_PREFERENCE",
                pending_value=pref_val,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang
            )

    if state == "TRAIN_SHOW_OPTIONS":
        lower_t = transcript.lower()
        route = data.get("route", "New Delhi → Jaipur")
        pref = data.get("seat_preference", "Window Seat")

        selected_train = "Shatabdi Express"
        selected_fare = "₹640"
        selected_class = "Chair Car (Coach C2)"
        selected_time = "Tomorrow, 07:30 AM"

        if "vande" in lower_t or "bharat" in lower_t or "fast" in lower_t or "tez" in lower_t:
            selected_train = "Vande Bharat Express"
            selected_fare = "₹890"
            selected_class = "Executive CC (Coach E1)"
            selected_time = "Tomorrow, 06:10 AM"
        elif "ashram" in lower_t or "sleeper" in lower_t or "sasta" in lower_t or "cheap" in lower_t or "260" in lower_t:
            selected_train = "Ashram Express"
            selected_fare = "₹260"
            selected_class = "Sleeper Class (Coach S4)"
            selected_time = "Tomorrow, 15:20 PM"
        elif "3a" in lower_t or "ac" in lower_t or "710" in lower_t:
            selected_train = "Ashram Express"
            selected_fare = "₹710"
            selected_class = "3-Tier AC (Coach B2)"
            selected_time = "Tomorrow, 15:20 PM"

        data["train_name"] = selected_train
        data["fare"] = selected_fare
        data["class_type"] = selected_class
        data["departure"] = selected_time

        ticket = {
            "train_name": f"{selected_train} • {selected_class}",
            "from_to": route,
            "departure": selected_time,
            "seat": f"{pref} (Berth 24)",
            "fare": selected_fare,
            "passengers": data.get("passengers", "1 Adult"),
            "status": "READY_FOR_CONFIRMATION"
        }

        resp_text = (
            f"शानदार! आपने {selected_train} ({selected_class}) चुनी है।\n"
            f"• किराया: {selected_fare}\n"
            f"• समय: {selected_time}\n"
            f"• सीट: {pref}\n\n"
            f"क्या आप यह टिकट बुक करना चाहते हैं? बोलिए 'हाँ बुक कर दो' या 'कन्फर्म करें'। "
        )

        resp_speech = (
            f"शानदार! आपने {selected_train} चुनी है। किराया है {selected_fare}। "
            f"समय है {selected_time}। क्या मैं यह टिकट फाइनल बुक कर दूँ? बोलिए हाँ कन्फर्म करें।"
        )

        return ChatResponse(
            recognized_intent="TRAIN_BOOKING",
            next_state="TRAIN_CONFIRM_BOOKING",
            question_hindi=resp_text,
            question_english=f"Selected {selected_train} ({selected_fare}). Confirm to book seat? Say 'Yes confirm'.",
            speech_text=resp_speech,
            status="ticket_preview",
            collected_data=data,
            form_type="TRAIN_TICKET",
            language=current_lang,
            ticket_data=ticket
        )

    if state == "TRAIN_CONFIRM_BOOKING":
        fare = data.get("fare", "₹640")
        train_name = data.get("train_name", "Selected Train")

        if is_affirmative(transcript):
            # Strict Zero-Dummy Payment Gate: Never claim completed or save fake PNR before payment!
            pending_ticket = {
                "train_name": train_name,
                "from_to": data.get("route", "Origin → Destination"),
                "departure": data.get("departure", "Tomorrow, 07:30 AM"),
                "seat": data.get("seat_preference", "Window Seat (Lower)"),
                "fare": fare,
                "passengers": data.get("passengers", "1 Adult"),
                "status": "PENDING_PAYMENT"
            }
            data["ticket_preview"] = pending_ticket

            prompts_text = {
                LANG_HINDI: f"बुकिंग विवरण स्वीकृत! कुल किराया {fare} है। रेज़रपे पेमेंट खोला जा रहा है। टिकट कन्फर्म करने के लिए भुगतान पूरा करें।",
                LANG_ENGLISH: f"Booking details confirmed! Total fare: {fare}. Opening Razorpay Checkout now. Please complete payment to confirm your booking.",
                LANG_HINGLISH: f"Booking summary confirm ho gaya! Total fare {fare} hai. Razorpay checkout open ho raha hai, payment complete karein.",
                LANG_TELUGU: f"బుకింగ్ వివరాలు నిర్ధారించబడ్డాయి! మొత్తం ఛార్జీ {fare}. టికెట్ కన్ఫర్మ్ చేయడానికి చెల్లింపు పూర్తి చేయండి.",
                LANG_TAMIL: f"முன்பதிவு விவரங்கள் உறுதி செய்யப்பட்டன! கட்டணம் {fare}. டிக்கெட்டை உறுதிப்படுத்த பணம் செலுத்தவும்."
            }
            prompts_speech = {
                LANG_HINDI: f"बुकिंग विवरण स्वीकृत। कुल किराया {fare} है। टिकट कन्फर्म करने के लिए कृपया रेज़रपे से भुगतान पूरा करें।",
                LANG_ENGLISH: f"Booking confirmed. Total fare is {fare}. Opening Razorpay payment checkout now. Please complete the payment.",
                LANG_HINGLISH: f"Booking confirm ho gaya. Total fare {fare} hai. Ticket confirm karne ke liye payment complete karein.",
                LANG_TELUGU: f"మొత్తం ఛార్జీ {fare}. టికెట్ కన్ఫర్మ్ చేయడానికి దయచేసి చెల్లింపు పూర్తి చేయండి.",
                LANG_TAMIL: f"கட்டணம் {fare}. டிக்கெட்டை உறுதிப்படுத்த பணம் செலுத்தவும்."
            }

            resp_text = prompts_text.get(current_lang, prompts_text[LANG_ENGLISH])
            resp_speech = prompts_speech.get(current_lang, prompts_speech[LANG_ENGLISH])

            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_CONFIRM_BOOKING",
                question_hindi=resp_text,
                question_english=prompts_text[LANG_ENGLISH],
                speech_text=resp_speech,
                status="ready_to_pay",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang,
                ticket_data=pending_ticket
            )
        else:
            return ChatResponse(
                recognized_intent="TRAIN_BOOKING",
                next_state="TRAIN_CONFIRM_BOOKING",
                question_hindi="टिकट बुक करने के लिए बोलिए: 'हाँ बुक कर दो' या बदलाव के लिए 'पीछे जाओ' बोलें।",
                question_english="To confirm booking, please say: 'Yes confirm' or say 'Go back' to modify.",
                speech_text="टिकट बुक करने के लिए बोलिए: हाँ कन्फर्म करें।",
                status="ticket_preview",
                collected_data=data,
                form_type="TRAIN_TICKET",
                language=current_lang,
                ticket_data=data.get("ticket_preview")
            )

    # ==========================================
    # FLOW: JOB APPLICATION (रोजगार एवं भर्ती)
    # ==========================================
    if state == "JOB_CONFIRM_SUBMISSION":
        if is_affirmative(transcript):
            job_title = data.get("job_title", "Gramin Computer Sahayak")
            candidate_name = data.get("full_name") or data.get("name", "Citizen Applicant")
            app_num = f"TRUESEVA-JOB-2026-{random.randint(10000, 99999)}"
            data["application_number"] = app_num
            data["status"] = "SUBMITTED"

            # Save to MongoDB Atlas
            save_job_application(data)

            if current_lang == LANG_HINDI:
                succ_text = (
                    f"बधाई हो! आपका नौकरी आवेदन सफलतापूर्वक जमा हो गया है!\n"
                    f"• संदर्भ संख्या: {app_num}\n"
                    f"• पद: {job_title}\n"
                    f"• उम्मीदवार: {candidate_name}\n"
                    f"• स्थिति: SUBMITTED (MongoDB Atlas में सुरक्षित)\n\n"
                    f"विभाग की ओर से आपको एसएमएस/ईमेल द्वारा सूचित किया जाएगा।"
                )
                succ_speech = f"बधाई हो! {job_title} के लिए आपका आवेदन सफलतापूर्वक जमा हो गया है। आपका संदर्भ नंबर है {app_num}।"
            elif current_lang == LANG_TELUGU:
                succ_text = (
                    f"అభినందనలు! మీ ఉద్యోగ దరఖాస్తు విజయవంతంగా సమర్పించబడింది!\n"
                    f"• రిఫరెన్స్ నంబర్: {app_num}\n"
                    f"• ఉద్యోగం: {job_title}\n"
                )
                succ_speech = f"అభినందనలు! {job_title} కోసం మీ దరఖాస్తు సమర్పించబడింది. రిఫరెన్స్ నంబర్ {app_num}."
            else:
                succ_text = (
                    f"Congratulations! Your job application has been successfully submitted!\n"
                    f"• Reference Number: {app_num}\n"
                    f"• Position: {job_title}\n"
                    f"• Candidate: {candidate_name}\n"
                    f"• Status: SUBMITTED (Recorded in MongoDB Atlas)\n\n"
                    f"You will receive further updates via SMS/Email."
                )
                succ_speech = f"Congratulations! Your application for {job_title} has been submitted successfully with reference number {app_num}."

            return ChatResponse(
                recognized_intent="JOB_APPLICATION",
                next_state="SUBMITTED",
                question_hindi=succ_text,
                question_english=succ_text,
                speech_text=succ_speech,
                status="submitted",
                collected_data=data,
                application_number=app_num,
                form_type="JOB_APPLICATION",
                language=current_lang,
                job_data={
                    "job_title": job_title,
                    "application_number": app_num,
                    "status": "SUBMITTED"
                }
            )
        else:
            return ChatResponse(
                recognized_intent="JOB_APPLICATION",
                next_state="JOB_CONFIRM_SUBMISSION",
                question_hindi="नौकरी आवेदन जमा करने के लिए बोलिए: 'हाँ सबमिट करो' या बटन दबाएं।",
                question_english="To submit this job application, please say: 'Yes submit' or tap Submit.",
                speech_text="आवेदन जमा करने के लिए बोलिए: हाँ सबमिट करें।",
                status="confirming",
                collected_data=data,
                form_type="JOB_APPLICATION",
                language=current_lang
            )

    # ==========================================
    # FLOW 1: CASTE CERTIFICATE (जाति प्रमाण पत्र)
    # ==========================================
    if state == "CAS_COLLECTING_NAME":
        extracted = clean_name(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("आवेदक का नाम (Name)", extracted, current_lang)
        return ChatResponse(
            recognized_intent="CASTE_CERTIFICATE",
            next_state="CAS_CONFIRM_NAME",
            pending_value=extracted,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="CASTE_CERTIFICATE",
            language=current_lang
        )

    if state == "CAS_CONFIRM_NAME":
        if is_affirmative(transcript):
            data["full_name"] = pending
            p = get_prompt("CAS_FATHER", current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_COLLECTING_FATHER",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "name")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("full_name", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_CONFIRM_NAME",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("full_name", current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_COLLECTING_NAME",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = clean_name(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("full_name", extracted, current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_CONFIRM_NAME",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )


    if state == "CAS_COLLECTING_FATHER":
        father_val = clean_name(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("पिता/संरक्षक का नाम", father_val, current_lang)
        return ChatResponse(
            recognized_intent="CASTE_CERTIFICATE",
            next_state="CAS_CONFIRM_FATHER",
            pending_value=father_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="CASTE_CERTIFICATE",
            language=current_lang
        )

    if state == "CAS_CONFIRM_FATHER":
        if is_affirmative(transcript):
            data["father_name"] = pending
            p = get_prompt("CAS_CATEGORY", current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_COLLECTING_CATEGORY",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "name")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("father_name", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_CONFIRM_FATHER",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("father_name", current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_COLLECTING_FATHER",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = clean_name(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("father_name", extracted, current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_CONFIRM_FATHER",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )


    if state == "CAS_COLLECTING_CATEGORY":
        cat_val = normalize_category(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("श्रेणी (Category)", cat_val, current_lang)
        return ChatResponse(
            recognized_intent="CASTE_CERTIFICATE",
            next_state="CAS_CONFIRM_CATEGORY",
            pending_value=cat_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="CASTE_CERTIFICATE",
            language=current_lang
        )

    if state == "CAS_CONFIRM_CATEGORY":
        if is_affirmative(transcript):
            data["category"] = pending
            p = get_prompt("CAS_SUBCASTE", current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_COLLECTING_SUBCASTE",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "category")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("category", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_CONFIRM_CATEGORY",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("category", current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_COLLECTING_CATEGORY",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = normalize_category(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("category", extracted, current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_CONFIRM_CATEGORY",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )


    if state == "CAS_COLLECTING_SUBCASTE":
        sub_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("उप-जाति (Sub-Caste)", sub_val, current_lang)
        return ChatResponse(
            recognized_intent="CASTE_CERTIFICATE",
            next_state="CAS_CONFIRM_SUBCASTE",
            pending_value=sub_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="CASTE_CERTIFICATE",
            language=current_lang
        )

    if state == "CAS_CONFIRM_SUBCASTE":
        if is_affirmative(transcript):
            data["sub_caste"] = pending
            p = get_prompt("INC_DISTRICT", current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_COLLECTING_DISTRICT",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("sub_caste", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_CONFIRM_SUBCASTE",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("sub_caste", current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_COLLECTING_SUBCASTE",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("sub_caste", extracted, current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_CONFIRM_SUBCASTE",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )


    if state == "CAS_COLLECTING_DISTRICT":
        dist_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("जिला व राज्य", dist_val, current_lang)
        return ChatResponse(
            recognized_intent="CASTE_CERTIFICATE",
            next_state="CAS_CONFIRM_DISTRICT",
            pending_value=dist_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="CASTE_CERTIFICATE",
            language=current_lang
        )

    if state == "CAS_CONFIRM_DISTRICT":
        if is_affirmative(transcript):
            data["district"] = pending
            p = get_prompt("COMMON_PHONE", current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_COLLECTING_PHONE",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("district", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_CONFIRM_DISTRICT",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("district", current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_COLLECTING_DISTRICT",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("district", extracted, current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_CONFIRM_DISTRICT",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )


    if state == "CAS_COLLECTING_PHONE":
        phone_val = extract_phone(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("मोबाइल नंबर", phone_val, current_lang)
        return ChatResponse(
            recognized_intent="CASTE_CERTIFICATE",
            next_state="CAS_CONFIRM_PHONE",
            pending_value=phone_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="CASTE_CERTIFICATE",
            language=current_lang
        )

    if state == "CAS_CONFIRM_PHONE":
        if is_affirmative(transcript):
            data["phone"] = pending
            data["mobile"] = pending

            name_val = data.get("full_name", "")
            father_val = data.get("father_name", "")
            cat_val = data.get("category", "")
            sub_val = data.get("sub_caste", "")
            dist_val = data.get("district", "")
            phone_val = data.get("phone", "")

            summary_text = (
                f"शानदार! जाति प्रमाण पत्र के सारे विवरण दर्ज हो गए हैं:\n"
                f"• आवेदक: {name_val}\n"
                f"• पिता: {father_val}\n"
                f"• श्रेणी: {cat_val}\n"
                f"• उप-जाति: {sub_val}\n"
                f"• जिला/राज्य: {dist_val}\n"
                f"• मोबाइल: {phone_val}\n\n"
                f"क्या आप जाति प्रमाण पत्र का आवेदन सबमिट करना चाहते हैं? बोलिए 'हाँ सबमिट करें'।"
            )
            summary_speech = (
                f"शानदार! जाति प्रमाण पत्र के सारे विवरण दर्ज हो गए हैं। "
                f"आवेदक {name_val}, पिता {father_val}, श्रेणी {cat_val}, "
                f"उप-जाति {sub_val}, स्थान {dist_val}, और मोबाइल {phone_val}. "
                f"क्या आप सबमिट करना चाहते हैं? बोलिए हाँ सबमिट करें।"
            )

            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_REVIEW_SUMMARY",
                question_hindi=summary_text,
                question_english="Caste Certificate details recorded. Would you like to submit? Say 'Yes submit'.",
                speech_text=summary_speech,
                status="review",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "phone")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("phone", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_CONFIRM_PHONE",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("phone", current_lang)
                return ChatResponse(
                    recognized_intent="CASTE_CERTIFICATE",
                    next_state="CAS_COLLECTING_PHONE",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="CASTE_CERTIFICATE",
                    language=current_lang
                )
        else:
            phone_val = extract_phone(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("phone", phone_val, current_lang)
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_CONFIRM_PHONE",
                pending_value=phone_val,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )


    if state == "CAS_REVIEW_SUMMARY":
        if is_affirmative(transcript):
            random_num = random.randint(1000, 9999)
            app_num = f"TRUESEVA-CAS-2026-{random_num}"
            data["application_number"] = app_num
            data["form_type"] = "CASTE_CERTIFICATE"

            save_application(data)

            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="SUBMITTED",
                question_hindi=f"बधाई हो! आपका जाति प्रमाण पत्र (Caste Certificate) आवेदन सफलतापूर्वक सबमिट हो गया है। आवेदन संख्या है: {app_num}.",
                question_english=f"Caste Certificate application submitted successfully. Application No: {app_num}.",
                speech_text=f"बधाई हो! आपका जाति प्रमाण पत्र आवेदन सबमिट हो गया है। आवेदन संख्या है {app_num}. धन्यवाद!",
                status="submitted",
                collected_data=data,
                application_number=app_num,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )
        else:
            return ChatResponse(
                recognized_intent="CASTE_CERTIFICATE",
                next_state="CAS_REVIEW_SUMMARY",
                question_hindi="सबमिट करने के लिए कहें: 'हाँ सबमिट करें' या यदि कुछ बदलना हो तो 'शुरू से शुरू करें' बोलें।",
                question_english="To submit, please say: 'Yes submit'.",
                speech_text="सबमिट करने के लिए कहें: हाँ सबमिट करें।",
                status="review",
                collected_data=data,
                form_type="CASTE_CERTIFICATE",
                language=current_lang
            )

    # ==========================================
    # FLOW 2: INCOME CERTIFICATE (आय प्रमाण पत्र)
    # ==========================================

    if state == "INC_COLLECTING_NAME":
        extracted = clean_name(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("आवेदक का नाम (Name)", extracted, current_lang)
        return ChatResponse(
            recognized_intent="INCOME_CERTIFICATE",
            next_state="INC_CONFIRM_NAME",
            pending_value=extracted,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="INCOME_CERTIFICATE",
            language=current_lang
        )

    if state == "INC_CONFIRM_NAME":
        if is_affirmative(transcript):
            data["full_name"] = pending
            p = get_prompt("INC_FATHER", current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_COLLECTING_FATHER",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "name")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("full_name", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_CONFIRM_NAME",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("full_name", current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_COLLECTING_NAME",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = clean_name(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("full_name", extracted, current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_CONFIRM_NAME",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )


    if state == "INC_COLLECTING_FATHER":
        father_val = clean_name(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("पिता या पति का नाम", father_val, current_lang)
        return ChatResponse(
            recognized_intent="INCOME_CERTIFICATE",
            next_state="INC_CONFIRM_FATHER",
            pending_value=father_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="INCOME_CERTIFICATE",
            language=current_lang
        )

    if state == "INC_CONFIRM_FATHER":
        if is_affirmative(transcript):
            data["father_name"] = pending
            p = get_prompt("INC_INCOME", current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_COLLECTING_INCOME",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "name")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("father_name", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_CONFIRM_FATHER",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("father_name", current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_COLLECTING_FATHER",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = clean_name(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("father_name", extracted, current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_CONFIRM_FATHER",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )


    if state == "INC_COLLECTING_INCOME":
        income_val = transcript.strip()
        q_text, q_speech, q_sub = get_confirmation_prompt("वार्षिक आय (Annual Income)", f"₹{income_val}", current_lang)
        return ChatResponse(
            recognized_intent="INCOME_CERTIFICATE",
            next_state="INC_CONFIRM_INCOME",
            pending_value=income_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="INCOME_CERTIFICATE",
            language=current_lang
        )

    if state == "INC_CONFIRM_INCOME":
        if is_affirmative(transcript):
            data["annual_income"] = pending
            p = get_prompt("INC_OCCUPATION", current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_COLLECTING_OCCUPATION",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("annual_income", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_CONFIRM_INCOME",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("annual_income", current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_COLLECTING_INCOME",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("annual_income", extracted, current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_CONFIRM_INCOME",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )


    if state == "INC_COLLECTING_OCCUPATION":
        occ_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("व्यवसाय (Occupation)", occ_val, current_lang)
        return ChatResponse(
            recognized_intent="INCOME_CERTIFICATE",
            next_state="INC_CONFIRM_OCCUPATION",
            pending_value=occ_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="INCOME_CERTIFICATE",
            language=current_lang
        )

    if state == "INC_CONFIRM_OCCUPATION":
        if is_affirmative(transcript):
            data["occupation"] = pending
            p = get_prompt("INC_DISTRICT", current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_COLLECTING_DISTRICT",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("occupation", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_CONFIRM_OCCUPATION",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("occupation", current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_COLLECTING_OCCUPATION",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("occupation", extracted, current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_CONFIRM_OCCUPATION",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )


    if state == "INC_COLLECTING_DISTRICT":
        dist_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("स्थान (District & State)", dist_val, current_lang)
        return ChatResponse(
            recognized_intent="INCOME_CERTIFICATE",
            next_state="INC_CONFIRM_DISTRICT",
            pending_value=dist_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="INCOME_CERTIFICATE",
            language=current_lang
        )

    if state == "INC_CONFIRM_DISTRICT":
        if is_affirmative(transcript):
            data["district"] = pending
            p = get_prompt("COMMON_PHONE", current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_COLLECTING_PHONE",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("district", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_CONFIRM_DISTRICT",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("district", current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_COLLECTING_DISTRICT",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
        else:
            extracted = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("district", extracted, current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_CONFIRM_DISTRICT",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )


    if state == "INC_COLLECTING_PHONE":
        phone_val = extract_phone(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("मोबाइल नंबर", phone_val, current_lang)
        return ChatResponse(
            recognized_intent="INCOME_CERTIFICATE",
            next_state="INC_CONFIRM_PHONE",
            pending_value=phone_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="INCOME_CERTIFICATE",
            language=current_lang
        )

    if state == "INC_CONFIRM_PHONE":
        if is_affirmative(transcript):
            data["phone"] = pending
            data["mobile"] = pending

            name_val = data.get("full_name", "")
            father_val = data.get("father_name", "")
            income_val = data.get("annual_income", "")
            occ_val = data.get("occupation", "")
            dist_val = data.get("district", "")
            phone_val = data.get("phone", "")

            summary_text = (
                f"शानदार! आय प्रमाण पत्र के सारे विवरण दर्ज हो गए हैं:\n"
                f"• आवेदक: {name_val}\n"
                f"• पिता/पति: {father_val}\n"
                f"• वार्षिक आय: {income_val}\n"
                f"• व्यवसाय: {occ_val}\n"
                f"• जिला/राज्य: {dist_val}\n"
                f"• मोबाइल: {phone_val}\n\n"
                f"क्या आप यह आवेदन सबमिट करना चाहते हैं? बोलिए 'हाँ सबमिट करें'।"
            )
            summary_speech = (
                f"शानदार! आय प्रमाण पत्र के सारे विवरण दर्ज हो गए हैं। "
                f"आवेदक {name_val}, पिता {father_val}, वार्षिक आय {income_val}, "
                f"स्थान {dist_val}, और मोबाइल नंबर {phone_val}. "
                f"क्या आप सबमिट करना चाहते हैं? बोलिए हाँ सबमिट करें।"
            )

            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_REVIEW_SUMMARY",
                question_hindi=summary_text,
                question_english="Income Certificate details recorded. Would you like to submit? Say 'Yes submit'.",
                speech_text=summary_speech,
                status="review",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "phone")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("phone", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_CONFIRM_PHONE",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("phone", current_lang)
                return ChatResponse(
                    recognized_intent="INCOME_CERTIFICATE",
                    next_state="INC_COLLECTING_PHONE",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="INCOME_CERTIFICATE",
                    language=current_lang
                )
        else:
            phone_val = extract_phone(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("phone", phone_val, current_lang)
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_CONFIRM_PHONE",
                pending_value=phone_val,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )


    if state == "INC_REVIEW_SUMMARY":
        if is_affirmative(transcript):
            random_num = random.randint(1000, 9999)
            app_num = f"TRUESEVA-INC-2026-{random_num}"
            data["application_number"] = app_num
            data["form_type"] = "INCOME_CERTIFICATE"

            save_application(data)

            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="SUBMITTED",
                question_hindi=f"बधाई हो! आपका आय प्रमाण पत्र आवेदन सफलतापूर्वक सबमिट हो गया है। आवेदन संख्या है: {app_num}.",
                question_english=f"Income Certificate application submitted successfully. Application No: {app_num}.",
                speech_text=f"बधाई हो! आपका आय प्रमाण पत्र आवेदन सबमिट हो गया है। आवेदन संख्या है {app_num}. धन्यवाद!",
                status="submitted",
                collected_data=data,
                application_number=app_num,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )
        else:
            return ChatResponse(
                recognized_intent="INCOME_CERTIFICATE",
                next_state="INC_REVIEW_SUMMARY",
                question_hindi="सबमिट करने के लिए कहें: 'हाँ सबमिट करें' या यदि कुछ बदलना हो तो 'शुरू से शुरू करें' बोलें।",
                question_english="To submit, please say: 'Yes submit'.",
                speech_text="सबमिट करने के लिए कहें: हाँ सबमिट करें।",
                status="review",
                collected_data=data,
                form_type="INCOME_CERTIFICATE",
                language=current_lang
            )

    # ==========================================
    # FLOW 3: NEET 2026 EXAM APPLICATION (नीट फॉर्म)
    # ==========================================

    if state == "COLLECTING_NAME":
        extracted_name = clean_name(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("नाम (Name)", extracted_name, current_lang)
        return ChatResponse(
            recognized_intent="NEET_APPLICATION",
            next_state="CONFIRMING_NAME",
            pending_value=extracted_name,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="NEET_2026",
            language=current_lang
        )

    if state == "CONFIRMING_NAME":
        if is_affirmative(transcript):
            data["full_name"] = pending
            p = get_prompt("NEET_DOB", current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="COLLECTING_DOB",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "name")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("full_name", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="CONFIRMING_NAME",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("full_name", current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="COLLECTING_NAME",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
        else:
            extracted = clean_name(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("full_name", extracted, current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="CONFIRMING_NAME",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )


    if state == "COLLECTING_DOB":
        dob_val = transcript.strip()
        q_text, q_speech, q_sub = get_confirmation_prompt("जन्म तिथि (DOB)", dob_val, current_lang)
        return ChatResponse(
            recognized_intent="NEET_APPLICATION",
            next_state="CONFIRMING_DOB",
            pending_value=dob_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="NEET_2026",
            language=current_lang
        )

    if state == "CONFIRMING_DOB":
        if is_affirmative(transcript):
            data["dob"] = pending
            p = get_prompt("NEET_GENDER", current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="COLLECTING_GENDER",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("dob", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="CONFIRMING_DOB",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("dob", current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="COLLECTING_DOB",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
        else:
            extracted = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("dob", extracted, current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="CONFIRMING_DOB",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )


    if state == "COLLECTING_GENDER":
        gender_val = normalize_gender(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("जेंडर (Gender)", gender_val, current_lang)
        return ChatResponse(
            recognized_intent="NEET_APPLICATION",
            next_state="CONFIRMING_GENDER",
            pending_value=gender_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="NEET_2026",
            language=current_lang
        )

    if state == "CONFIRMING_GENDER":
        if is_affirmative(transcript):
            data["gender"] = pending
            p = get_prompt("NEET_CATEGORY", current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="COLLECTING_CATEGORY",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "gender")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("gender", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="CONFIRMING_GENDER",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("gender", current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="COLLECTING_GENDER",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
        else:
            extracted = normalize_gender(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("gender", extracted, current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="CONFIRMING_GENDER",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )


    if state == "COLLECTING_CATEGORY":
        category_val = normalize_category(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("श्रेणी (Category)", category_val, current_lang)
        return ChatResponse(
            recognized_intent="NEET_APPLICATION",
            next_state="CONFIRMING_CATEGORY",
            pending_value=category_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="NEET_2026",
            language=current_lang
        )

    if state == "CONFIRMING_CATEGORY":
        if is_affirmative(transcript):
            data["category"] = pending
            p = get_prompt("NEET_STATE", current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="COLLECTING_STATE",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "category")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("category", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="CONFIRMING_CATEGORY",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("category", current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="COLLECTING_CATEGORY",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
        else:
            extracted = normalize_category(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("category", extracted, current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="CONFIRMING_CATEGORY",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )


    if state == "COLLECTING_STATE":
        state_val = transcript.strip().title()
        q_text, q_speech, q_sub = get_confirmation_prompt("राज्य (State)", state_val, current_lang)
        return ChatResponse(
            recognized_intent="NEET_APPLICATION",
            next_state="CONFIRMING_STATE",
            pending_value=state_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="NEET_2026",
            language=current_lang
        )

    if state == "CONFIRMING_STATE":
        if is_affirmative(transcript):
            data["state"] = pending
            p = get_prompt("COMMON_PHONE", current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="COLLECTING_PHONE",
                question_hindi=p["text"],
                question_english=p["sub"],
                speech_text=p["speech"],
                status="success",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "text")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("state", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="CONFIRMING_STATE",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("state", current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="COLLECTING_STATE",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
        else:
            extracted = transcript.strip().title()
            q_text, q_speech, q_sub = get_confirmation_prompt("state", extracted, current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="CONFIRMING_STATE",
                pending_value=extracted,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )


    if state == "COLLECTING_PHONE":
        phone_val = extract_phone(transcript)
        q_text, q_speech, q_sub = get_confirmation_prompt("मोबाइल नंबर", phone_val, current_lang)
        return ChatResponse(
            recognized_intent="NEET_APPLICATION",
            next_state="CONFIRMING_PHONE",
            pending_value=phone_val,
            question_hindi=q_text,
            question_english=q_sub,
            speech_text=q_speech,
            status="confirming",
            collected_data=data,
            form_type="NEET_2026",
            language=current_lang
        )

    if state == "CONFIRMING_PHONE":
        if is_affirmative(transcript):
            data["phone"] = pending
            data["mobile"] = pending

            name_val = data.get("full_name", "")
            dob_val = data.get("dob", "")
            gender_val = data.get("gender", "")
            cat_val = data.get("category", "")
            state_val = data.get("state", "")
            phone_val = data.get("phone", "")

            summary_hindi = (
                f"शानदार! NEET 2026 के सारे विवरण दर्ज हो गए हैं:\n"
                f"• नाम: {name_val}\n"
                f"• जन्म तिथि: {dob_val}\n"
                f"• जेंडर: {gender_val}\n"
                f"• श्रेणी: {cat_val}\n"
                f"• राज्य: {state_val}\n"
                f"• मोबाइल: {phone_val}\n\n"
                f"क्या आप यह फॉर्म सबमिट करना चाहते हैं? बोलिए 'हाँ सबमिट करें'।"
            )
            summary_speech = (
                f"शानदार! आपके सारे विवरण दर्ज हो गए हैं। "
                f"नाम {name_val}, जन्म तिथि {dob_val}, जेंडर {gender_val}, "
                f"श्रेणी {cat_val}, राज्य {state_val}, और मोबाइल {phone_val}. "
                f"क्या आप यह फॉर्म सबमिट करना चाहते हैं? बोलिए हाँ सबमिट करें।"
            )

            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="REVIEW_SUMMARY",
                question_hindi=summary_hindi,
                question_english="All NEET details recorded. Would you like to submit? Say 'Yes submit'.",
                speech_text=summary_speech,
                status="review",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )
        elif is_correction_or_negative(transcript):
            corrected = extract_correction_value(transcript, "phone")
            if corrected:
                q_text, q_speech, q_sub = get_confirmation_prompt("phone", corrected, current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="CONFIRMING_PHONE",
                    pending_value=corrected,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="confirming",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
            else:
                q_text, q_speech, q_sub = get_reask_prompt("phone", current_lang)
                return ChatResponse(
                    recognized_intent="NEET_APPLICATION",
                    next_state="COLLECTING_PHONE",
                    pending_value=None,
                    question_hindi=q_text,
                    question_english=q_sub,
                    speech_text=q_speech,
                    status="reask",
                    collected_data=data,
                    form_type="NEET_2026",
                    language=current_lang
                )
        else:
            phone_val = extract_phone(transcript)
            q_text, q_speech, q_sub = get_confirmation_prompt("phone", phone_val, current_lang)
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="CONFIRMING_PHONE",
                pending_value=phone_val,
                question_hindi=q_text,
                question_english=q_sub,
                speech_text=q_speech,
                status="confirming",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )


    if state == "REVIEW_SUMMARY":
        if is_affirmative(transcript):
            random_num = random.randint(1000, 9999)
            app_num = f"TRUESEVA-NEET-2026-{random_num}"
            data["application_number"] = app_num
            data["form_type"] = "NEET_2026"

            save_application(data)

            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="SUBMITTED",
                question_hindi=f"बधाई हो! आपका NEET 2026 फॉर्म सफलतापूर्वक सबमिट हो गया है। आपका एप्लीकेशन नंबर है: {app_num}.",
                question_english=f"NEET 2026 application submitted successfully. Application No: {app_num}.",
                speech_text=f"बधाई हो! आपका नीट 2026 फॉर्म सफलतापूर्वक सबमिट हो गया है। आपका एप्लीकेशन नंबर है {app_num}. धन्यवाद!",
                status="submitted",
                collected_data=data,
                application_number=app_num,
                form_type="NEET_2026",
                language=current_lang
            )
        else:
            return ChatResponse(
                recognized_intent="NEET_APPLICATION",
                next_state="REVIEW_SUMMARY",
                question_hindi="फॉर्म सबमिट करने के लिए कहें: 'हाँ सबमिट करें'।",
                question_english="To submit, please say: 'Yes submit'.",
                speech_text="फॉर्म सबमिट करने के लिए कहें: हाँ सबमिट करें।",
                status="review",
                collected_data=data,
                form_type="NEET_2026",
                language=current_lang
            )

    # SUBMITTED STATE
    return ChatResponse(
        recognized_intent=form_type or "APPLICATION",
        next_state="SUBMITTED",
        question_hindi="फॉर्म पहले ही सबमिट हो चुका है। नया फॉर्म भरने के लिए 'शुरू से शुरू करें' बटन दबाएं।",
        question_english="Form already submitted. Tap 'Start Over' to fill a new form.",
        speech_text="फॉर्म पहले ही सबमिट हो चुका है। नया फॉर्म भरने के लिए शुरू से शुरू करें बटन दबाएं।",
        status="submitted",
        collected_data=data,
        application_number=data.get("application_number"),
        form_type=form_type,
        language=current_lang
    )

def process_message(request: ChatRequest) -> ChatResponse:
    """
    TrueSeva Core Conversation Router with Multilingual Routing Contract + RAG Memory:
    1. Loads / creates session from MongoDB Atlas.
    2. Hydrates slots & checks if user query is a follow-up on offered options (train timings, fares, etc.).
    3. If follow-up, uses Gemini RAG to answer without resetting flow.
    4. Otherwise, executes core state machine.
    5. Saves turns to chat_messages and updates chat_sessions in MongoDB Atlas.
    6. Returns ChatResponse with session_id, display_text (app_language), spoken_text (vernacular).
    """
    import uuid
    session_id = request.session_id or f"session_{uuid.uuid4().hex[:12]}"
    user_id = request.user_id or "anonymous"

    # Fetch or create session in MongoDB Atlas
    session = get_chat_session(session_id)
    if not session:
        session = create_chat_session(user_id=user_id, session_id=session_id)

    active_flow = session.get("active_flow")
    active_state = session.get("active_state") or request.current_state or "INIT"
    context_slots = dict(session.get("context_slots") or {})
    offered_options = list(session.get("offered_options") or [])

    # Check for explicit restart
    if is_explicit_restart(request.transcript):
        update_chat_session(session_id, {
            "active_flow": None,
            "active_state": "INIT",
            "context_slots": {},
            "offered_options": []
        })
        request.current_state = "INIT"
        request.collected_data = {}
        active_flow = None
        offered_options = []
    else:
        # Hydrate slots from session memory
        if not request.collected_data and context_slots:
            request.collected_data = dict(context_slots)
        elif request.collected_data and context_slots:
            merged = dict(context_slots)
            merged.update(request.collected_data)
            request.collected_data = merged

    # If state was passed as INIT but we have active_flow and offered_options,
    # or if in TRAIN_SHOW_OPTIONS:
    is_options_active = (
        (offered_options and len(offered_options) > 0) or
        (request.current_state in ["TRAIN_SHOW_OPTIONS", "TICKET_SHOW_OPTIONS", "TICKET_CONFIRM_BOOKING"]) or
        (active_state in ["TRAIN_SHOW_OPTIONS", "TICKET_SHOW_OPTIONS", "TICKET_CONFIRM_BOOKING"])
    )

    active_fallback = request.language or "en"
    detected_lang = detect_language(request.transcript or "", default_lang=active_fallback)
    if not detected_lang or detected_lang == "unknown":
        detected_lang = "en"

    # Step 1: Immediately persist incoming user utterance to MongoDB Atlas
    save_chat_message(
        session_id=session_id,
        role="user",
        display_text=request.transcript,
        spoken_text=request.transcript,
        detected_language=detected_lang,
        user_id=user_id
    )

    # Step 2: Retrieve full RAG context (recent 15 messages + cross-session facts + past bookings)
    user_rag_context = retrieve_user_context_rag(user_id=user_id, current_query=request.transcript, session_id=session_id)

    if is_options_active and not is_explicit_restart(request.transcript):
        # Retrieve recent turns for RAG grounding
        recent_msgs = get_session_messages(session_id, limit=12)
        rag_history = [{"role": m.get("role"), "text": m.get("display_text") or m.get("spoken_text")} for m in recent_msgs]

        rag_res = handle_followup_with_rag(
            transcript=request.transcript,
            active_flow=active_flow or request.form_type or "TRAIN_BOOKING",
            active_state=request.current_state or active_state,
            context_slots=request.collected_data or context_slots,
            offered_options=offered_options,
            recent_messages=rag_history,
            spoken_language=detected_lang,
            app_language=request.app_language or "en",
            past_context=user_rag_context
        )

        if rag_res:
            intent_type = rag_res.get("intent_type")
            if intent_type in ["INFO_QUERY", "GENERAL_FOLLOWUP"]:
                resp = ChatResponse(
                    session_id=session_id,
                    user_id=user_id,
                    recognized_intent=active_flow or "TRAIN_BOOKING",
                    next_state="TRAIN_SHOW_OPTIONS",
                    question_hindi=rag_res.get("display_text", ""),
                    question_english=rag_res.get("display_text", ""),
                    speech_text=rag_res.get("spoken_text", ""),
                    status="options",
                    collected_data=request.collected_data or context_slots,
                    form_type=active_flow or "TRAIN_TICKET",
                    language=detected_lang,
                    display_text=rag_res.get("display_text", ""),
                    spoken_text=rag_res.get("spoken_text", ""),
                    detected_language=detected_lang,
                    options_data={"trains": offered_options, "route": (request.collected_data or {}).get("route")},
                    ticket_data=(request.collected_data or {}).get("ticket_preview")
                )
                save_chat_message(session_id, "assistant", resp.display_text, resp.spoken_text, detected_lang, metadata={"next_state": "TRAIN_SHOW_OPTIONS", "form_type": resp.form_type}, user_id=user_id)
                update_chat_session(session_id, {
                    "active_flow": active_flow or "TRAIN_BOOKING",
                    "active_state": "TRAIN_SHOW_OPTIONS",
                    "context_slots": resp.collected_data,
                    "offered_options": offered_options
                })
                return resp

            elif intent_type == "SELECT_OPTION":
                sel_idx = rag_res.get("selected_option_index")
                sel_name = rag_res.get("selected_option_name")
                chosen_opt = None
                if sel_idx is not None and 0 <= sel_idx < len(offered_options):
                    chosen_opt = offered_options[sel_idx]
                elif sel_name:
                    for opt in offered_options:
                        if sel_name.lower() in (opt.get("name") or opt.get("train_name", "")).lower():
                            chosen_opt = opt
                            break
                if not chosen_opt and offered_options:
                    chosen_opt = offered_options[0]

                data = dict(request.collected_data or context_slots)
                train_name = chosen_opt.get("name") or chosen_opt.get("train_name") or "Selected Train"
                dep = chosen_opt.get("departure") or "Tomorrow"
                classes = chosen_opt.get("classes") or []
                fare = chosen_opt.get("fare") or (classes[0].get("price") if classes else "₹480")
                class_name = chosen_opt.get("class_name") or (classes[0].get("name") if classes else "Standard")

                data["train_name"] = train_name
                data["departure"] = dep
                data["fare"] = fare
                data["class_type"] = class_name
                route = data.get("route") or f"{data.get('origin', 'City A')} → {data.get('destination', 'City B')}"

                ticket = {
                    "train_name": f"{train_name} • {class_name}",
                    "from_to": route,
                    "departure": dep,
                    "seat": f"{data.get('seat_preference', 'Window Seat')} (Confirmed)",
                    "fare": str(fare),
                    "passengers": data.get("passengers", "1 Adult"),
                    "status": "READY_FOR_CONFIRMATION"
                }
                data["ticket_preview"] = ticket

                resp_disp = f"Selected {train_name} ({fare}). Departure: {dep}. Would you like to confirm this booking? Say 'Yes confirm' or 'Book ticket'."
                resp_spoken = f"Selected {train_name}. Fare is {fare}. Departure is {dep}. Would you like to confirm this ticket? Say yes confirm."

                resp = ChatResponse(
                    session_id=session_id,
                    user_id=user_id,
                    recognized_intent="TRAIN_BOOKING",
                    next_state="TRAIN_CONFIRM_BOOKING",
                    question_hindi=resp_disp,
                    question_english=resp_disp,
                    speech_text=resp_spoken,
                    status="ticket_preview",
                    collected_data=data,
                    form_type="TRAIN_TICKET",
                    language=detected_lang,
                    display_text=resp_disp,
                    spoken_text=resp_spoken,
                    detected_language=detected_lang,
                    ticket_data=ticket
                )
                save_chat_message(session_id, "assistant", resp_disp, resp_spoken, detected_lang, metadata={"next_state": "TRAIN_CONFIRM_BOOKING", "form_type": "TRAIN_TICKET"}, user_id=user_id)
                update_chat_session(session_id, {
                    "active_flow": "TRAIN_BOOKING",
                    "active_state": "TRAIN_CONFIRM_BOOKING",
                    "context_slots": data,
                    "offered_options": offered_options
                })
                return resp

    # Core State Machine
    raw_response = _process_message_internal(request)

    # 1. Determine spoken language detected from user's voice / transcript
    raw_response.detected_language = detected_lang
    raw_response.spoken_text = raw_response.speech_text or raw_response.question_hindi or raw_response.question_english
    raw_response.language = detected_lang

    # 2. Selected App UI Language for screen display text
    app_lang = request.app_language or "en"
    if app_lang == detected_lang:
        raw_response.display_text = raw_response.speech_text or raw_response.question_hindi or raw_response.question_english
    elif app_lang == LANG_ENGLISH:
        raw_response.display_text = raw_response.question_english or raw_response.speech_text
    elif app_lang == LANG_HINDI:
        if raw_response.question_hindi and any('\u0900' <= c <= '\u097F' for c in raw_response.question_hindi):
            raw_response.display_text = raw_response.question_hindi
        else:
            try:
                q_text, _, _ = get_question_for_state(raw_response.next_state, raw_response.form_type, raw_response.pending_value, LANG_HINDI)
                raw_response.display_text = q_text or raw_response.question_hindi or raw_response.question_english
            except Exception:
                raw_response.display_text = raw_response.question_hindi or raw_response.question_english
    else:
        try:
            q_text, _, q_sub = get_question_for_state(raw_response.next_state, raw_response.form_type, raw_response.pending_value, app_lang)
            raw_response.display_text = q_text or q_sub or raw_response.question_english or raw_response.question_hindi
        except Exception:
            raw_response.display_text = raw_response.question_english or raw_response.question_hindi

    # 3. Extract and cache newly found offered options (trains/buses/flights)
    new_options = offered_options
    if raw_response.options_data:
        trains = raw_response.options_data.get("trains")
        if trains and isinstance(trains, list):
            new_options = trains
        elif "options" in raw_response.options_data:
            new_options = raw_response.options_data.get("options", [])

    raw_response.session_id = session_id
    raw_response.user_id = user_id

    # 4. Save assistant reply to MongoDB Atlas chat_messages & update chat_sessions
    save_chat_message(
        session_id=session_id,
        role="assistant",
        display_text=raw_response.display_text,
        spoken_text=raw_response.spoken_text,
        detected_language=detected_lang,
        metadata={"next_state": raw_response.next_state, "form_type": raw_response.form_type},
        user_id=user_id
    )
    update_chat_session(session_id, {
        "active_flow": raw_response.form_type or active_flow,
        "active_state": raw_response.next_state,
        "context_slots": raw_response.collected_data,
        "offered_options": new_options
    })

    return raw_response

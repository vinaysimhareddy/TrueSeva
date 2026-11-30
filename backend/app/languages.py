"""
Multilingual Configuration and Prompt Dictionary for TrueSeva
Supports:
1. Hindi (hi)
2. English (en)
3. Hinglish (hinglish)
4. Tamil (ta)
5. Telugu (te)
"""

import re
from typing import Dict, Any, Tuple, Optional

LANG_HINDI = "hi"
LANG_ENGLISH = "en"
LANG_HINGLISH = "hinglish"
LANG_TAMIL = "ta"
LANG_TELUGU = "te"

LANGUAGE_META = {
    LANG_HINDI: {"label": "हिन्दी", "bcp47": "hi-IN", "speech_lang": "hi-IN"},
    LANG_ENGLISH: {"label": "English", "bcp47": "en-IN", "speech_lang": "en-IN"},
    LANG_HINGLISH: {"label": "Hinglish", "bcp47": "hi-IN", "speech_lang": "hi-IN"},
    LANG_TAMIL: {"label": "தமிழ்", "bcp47": "ta-IN", "speech_lang": "ta-IN"},
    LANG_TELUGU: {"label": "తెలుగు", "bcp47": "te-IN", "speech_lang": "te-IN"},
}

TAMIL_LATIN_SIGS = [
    "vinnappam", "peru", "peyar", "thappu", "thavaru", "aama", "aamam", "illai", "seri", "seriya",
    "kudumbam", "varumana", "pesunga", "unggal", "kulam", "saathi", "saadhip", "thervu", "vendum",
    "seiyavum", "poga", "engae", "eppothu", "eppadi", "evvalavu", "nandri", "enakku", "naalai"
]

TELUGU_LATIN_SIGS = [
    "dharakhastu", "peru", "avunu", "kadu", "ledu", "sari", "sare", "thappu", "matladandi",
    "kavali", "cheyali", "cheyandi", "vellali", "ticketu", "railu", "meeru", "aadhayam", "pariksha",
    "kula", "dhruveekarana", "undha", "cheppandi", "eppudu", "ekkada", "yentha", "choodandi", "nenu", "naaku", "repu",
    "nundi", "ki", "lo", "kosam", "inka", "entha", "chesi", "chudandi", "undi", "lekapothe", "manchi", "twaraga",
    "namaskaram", "ela"
]

HINGLISH_LATIN_SIGS = [
    "karna", "karni", "bharna", "bharni", "chahiye", "naam", "shuru", "theek", "sahi", "bolo", "baat", "karo",
    "mera", "meri", "humko", "praman", "patra", "mujhe", "jana", "bharo", "kal",
    "bhai", "kripya", "gadi", "gaadi", "batao", "batayein", "kijiye", "badlo", "aur",
    "liye", "kitna", "kab", "hai", "haan", "nahi", "nahin", "na", "aap", "tum", "kya", "kaise",
    "kyun", "kabtak", "dekho", "chalo", "bataiye", "hoga", "hogi"
]

ENGLISH_WORDS = [
    "i", "need", "want", "book", "ticket", "tickets", "train", "tomorrow",
    "travel", "please", "help", "me", "fill", "the", "my", "yes", "no", "is",
    "what", "where", "how", "when", "departure", "seat", "sleeper", "passenger", "passengers",
    "application", "income", "certificate", "caste", "exam", "name", "confirm", "correct", "wrong"
]

def detect_language(text: str, default_lang: str = LANG_ENGLISH) -> str:
    cleaned = text.strip()
    if not cleaned:
        return default_lang or LANG_ENGLISH

    # 1. Native script detection
    if re.search(r"[\u0B80-\u0BFF]", cleaned):
        return LANG_TAMIL
    if re.search(r"[\u0C00-\u0C7F]", cleaned):
        return LANG_TELUGU
    if re.search(r"[\u0900-\u097F]", cleaned):
        return LANG_HINDI

    lower_words = set(re.findall(r"\w+", cleaned.lower()))

    # 2. Count distinctive indicators
    te_match = any(w in lower_words for w in TELUGU_LATIN_SIGS)
    ta_match = any(w in lower_words for w in TAMIL_LATIN_SIGS)
    hi_match = any(w in lower_words for w in HINGLISH_LATIN_SIGS)
    en_match = any(w in lower_words for w in ENGLISH_WORDS)

    if te_match:
        return LANG_TELUGU
    if ta_match:
        return LANG_TAMIL
    if hi_match:
        return LANG_HINGLISH
    if en_match:
        return LANG_ENGLISH

    return default_lang or LANG_ENGLISH

FIELD_LABELS = {
    "full_name": {
        LANG_HINDI: "पूरा नाम",
        LANG_ENGLISH: "full name",
        LANG_HINGLISH: "poora naam",
        LANG_TAMIL: "முழுப் பெயர்",
        LANG_TELUGU: "పూర్తి పేరు",
    },
    "name": {
        LANG_HINDI: "नाम",
        LANG_ENGLISH: "name",
        LANG_HINGLISH: "naam",
        LANG_TAMIL: "பெயர்",
        LANG_TELUGU: "పేరు",
    },
    "dob": {
        LANG_HINDI: "जन्म तिथि",
        LANG_ENGLISH: "date of birth",
        LANG_HINGLISH: "date of birth",
        LANG_TAMIL: "பிறந்த தேதி",
        LANG_TELUGU: "పుట్టిన తేదీ",
    },
    "gender": {
        LANG_HINDI: "जेंडर (लिंग)",
        LANG_ENGLISH: "gender",
        LANG_HINGLISH: "gender",
        LANG_TAMIL: "பாலினம்",
        LANG_TELUGU: "లింగం",
    },
    "category": {
        LANG_HINDI: "आरक्षण श्रेणी",
        LANG_ENGLISH: "reservation category",
        LANG_HINGLISH: "category",
        LANG_TAMIL: "இடஒதுக்கீடு பிரிவு",
        LANG_TELUGU: "రిజర్వేషన్ కేటగిరీ",
    },
    "state": {
        LANG_HINDI: "गृह राज्य (निवास)",
        LANG_ENGLISH: "domicile state",
        LANG_HINGLISH: "home state",
        LANG_TAMIL: "சொந்த மாநிலம்",
        LANG_TELUGU: "నివాస రాష్ట్రం",
    },
    "phone": {
        LANG_HINDI: "मोबाइल नंबर",
        LANG_ENGLISH: "mobile number",
        LANG_HINGLISH: "mobile number",
        LANG_TAMIL: "அலைபேசி எண்",
        LANG_TELUGU: "మొబైల్ నంబర్",
    },
    "mobile": {
        LANG_HINDI: "मोबाइल नंबर",
        LANG_ENGLISH: "mobile number",
        LANG_HINGLISH: "mobile number",
        LANG_TAMIL: "அலைபேசி எண்",
        LANG_TELUGU: "మొబైల్ నంబర్",
    },
    "father_name": {
        LANG_HINDI: "पिता या अभिभावक का नाम",
        LANG_ENGLISH: "father's name",
        LANG_HINGLISH: "father ka naam",
        LANG_TAMIL: "தந்தை பெயர்",
        LANG_TELUGU: "తండ్రి పేరు",
    },
    "annual_income": {
        LANG_HINDI: "वार्षिक पारिवारिक आय",
        LANG_ENGLISH: "annual family income",
        LANG_HINGLISH: "annual family income",
        LANG_TAMIL: "ஆண்டு வருமானம்",
        LANG_TELUGU: "వార్షిక కుటుంబ ఆదాయం",
    },
    "occupation": {
        LANG_HINDI: "व्यवसाय या आजीविका",
        LANG_ENGLISH: "occupation",
        LANG_HINGLISH: "occupation",
        LANG_TAMIL: "தொழில்",
        LANG_TELUGU: "వృత్తి",
    },
    "district": {
        LANG_HINDI: "जिला एवं राज्य",
        LANG_ENGLISH: "district and state",
        LANG_HINGLISH: "district aur state",
        LANG_TAMIL: "மாவட்டம் மற்றும் மாநிலம்",
        LANG_TELUGU: "జిల్లా మరియు రాష్ట్రం",
    },
    "sub_caste": {
        LANG_HINDI: "उप-जाति या समुदाय",
        LANG_ENGLISH: "sub-caste or community",
        LANG_HINGLISH: "sub-caste",
        LANG_TAMIL: "உட்பிரிவு அல்லது சாதிப் பெயர்",
        LANG_TELUGU: "ఉపకులం లేదా సబ్-కాస్ట్",
    },
    "route": {
        LANG_HINDI: "यात्रा मार्ग (कहाँ से कहाँ)",
        LANG_ENGLISH: "travel route",
        LANG_HINGLISH: "travel route",
        LANG_TAMIL: "பயண வழி",
        LANG_TELUGU: "ప్రయాణ మార్గం",
    },
    "travel_date": {
        LANG_HINDI: "यात्रा की तारीख",
        LANG_ENGLISH: "travel date",
        LANG_HINGLISH: "travel date",
        LANG_TAMIL: "பயண தேதி",
        LANG_TELUGU: "ప్రయాణ తేదీ",
    },
    "passengers": {
        LANG_HINDI: "यात्रियों की संख्या",
        LANG_ENGLISH: "number of passengers",
        LANG_HINGLISH: "passengers ki sankhya",
        LANG_TAMIL: "பயணிகள் எண்ணிக்கை",
        LANG_TELUGU: "ప్రయాణికుల సంఖ్య",
    },
    "class_type": {
        LANG_HINDI: "पसंदीदा क्लास",
        LANG_ENGLISH: "travel class",
        LANG_HINGLISH: "travel class",
        LANG_TAMIL: "பயண வகுப்பு",
        LANG_TELUGU: "ప్రయాణ తరగతి",
    },
    "seat_preference": {
        LANG_HINDI: "सीट प्राथमिकता",
        LANG_ENGLISH: "seat preference",
        LANG_HINGLISH: "seat preference",
        LANG_TAMIL: "இருக்கை விருப்பம்",
        LANG_TELUGU: "సీటు ప్రాధాన్యత",
    },
}

def get_field_label(field_key: str, lang: str) -> str:
    clean_key = field_key.lower().strip()
    # Normalize common variants
    if "father" in clean_key:
        clean_key = "father_name"
    elif "income" in clean_key:
        clean_key = "annual_income"
    elif "sub" in clean_key or "caste" in clean_key:
        clean_key = "sub_caste"
    elif "dist" in clean_key:
        clean_key = "district"
    elif "occup" in clean_key:
        clean_key = "occupation"
    elif "phone" in clean_key or "mob" in clean_key:
        clean_key = "phone"
    elif "cat" in clean_key:
        clean_key = "category"
    elif "state" in clean_key:
        clean_key = "state"
    elif "dob" in clean_key or "birth" in clean_key:
        clean_key = "dob"
    elif "gender" in clean_key:
        clean_key = "gender"
    elif "name" in clean_key:
        clean_key = "full_name"

    labels = FIELD_LABELS.get(clean_key, {})
    return labels.get(lang, labels.get(LANG_HINDI, field_key))

# Multilingual Question & Prompt Dictionary
PROMPTS = {

    # Train Ticket Booking Flow
    "TRAIN_START": {
        LANG_HINDI: {
            "text": "नमस्ते! ट्रेन टिकट बुकिंग में आपका स्वागत है। आप कहाँ से कहाँ तक यात्रा करना चाहते हैं? (जैसे: नई दिल्ली से जयपुर)",
            "speech": "नमस्ते! ट्रेन टिकट बुकिंग में आपका स्वागत है। आप कहाँ से कहाँ तक यात्रा करना चाहते हैं? जैसे नई दिल्ली से जयपुर।",
            "sub": "Where are you traveling from and where to? (e.g., New Delhi to Jaipur)"
        },
        LANG_ENGLISH: {
            "text": "Hello! Welcome to train ticket booking. Where from and where to would you like to travel? (e.g., New Delhi to Jaipur)",
            "speech": "Hello! Welcome to train ticket booking. Where from and where to would you like to travel? For example, New Delhi to Jaipur.",
            "sub": "Where from and where to? (e.g., New Delhi to Jaipur)"
        },
        LANG_HINGLISH: {
            "text": "Namaste! Train ticket booking shuru karte hain. Aap kahan se kahan tak travel karna chahte hain? (Jaise: New Delhi to Jaipur)",
            "speech": "नमस्ते! ट्रेन टिकट बुकिंग शुरू करते हैं। आप कहाँ से कहाँ तक यात्रा करना चाहते हैं? जैसे नई दिल्ली से जयपुर।",
            "sub": "Where from and where to? (e.g., New Delhi to Jaipur)"
        },
        LANG_TAMIL: {
            "text": "வணக்கம்! ரயில் டிக்கெட் முன்பதிவு தொடங்குகிறது. நீங்கள் எங்கிருந்து எங்கு செல்ல வேண்டும்? (உதாரணம்: சென்னை முதல் மதுரை)",
            "speech": "வணக்கம்! ரயில் டிக்கெட் முன்பதிவு தொடங்குகிறது. நீங்கள் எங்கிருந்து எங்கு செல்ல வேண்டும்? உதாரணம் சென்னை முதல் மதுரை.",
            "sub": "Where from and where to? (e.g., Chennai to Madurai)"
        },
        LANG_TELUGU: {
            "text": "నమస్కారం! రైలు టికెట్ బుకింగ్ ప్రారంభిస్తున్నాం. మీరు ఎక్కడి నుండి ఎక్కడికి ప్రయాణించాలనుకుంటున్నారు? (ఉదాహరణ: హైదరాబాద్ నుండి విజయవాడ)",
            "speech": "నమస్కారం! రైలు టికెట్ బుకింగ్ ప్రారంభిస్తున్నాం. మీరు ఎక్కడి నుండి ఎక్కడికి ప్రయాణించాలనుకుంటున్నారు?",
            "sub": "Where from and where to? (e.g., Hyderabad to Vijayawada)"
        },
    },

    "TRAIN_DATE": {
        LANG_HINDI: {
            "text": "यात्रा किस तारीख को करनी है? जैसे: 'कल', '15 मार्च', या 'अगले सोमवार' बोलें।",
            "speech": "धन्यवाद! यात्रा किस तारीख को करनी है? जैसे कल, या पंद्रह मार्च।",
            "sub": "On which date would you like to travel? (e.g., Tomorrow, 15 March)"
        },
        LANG_ENGLISH: {
            "text": "On which date would you like to travel? (e.g., Tomorrow, 15 March, or next Monday)",
            "speech": "Thank you! On which date would you like to travel? For example, tomorrow, or 15 March.",
            "sub": "Travel date (e.g., Tomorrow, 15 March)"
        },
        LANG_HINGLISH: {
            "text": "Travel kis date ko karna hai? Jaise: 'Kal', '15 March', ya 'agle hafte'.",
            "speech": "धन्यवाद! ट्रेवल किस तारीख को करना है? जैसे कल या पंद्रह मार्च।",
            "sub": "Travel date (e.g., Tomorrow, 15 March)"
        },
        LANG_TAMIL: {
            "text": "பயணம் எந்த தேதியில் செய்ய வேண்டும்? (உதாரணம்: நாளை, 15 மார்ச்)",
            "speech": "நன்றி! பயணம் எந்த தேதியில் செய்ய வேண்டும்? உதாரணம் நாளை, அல்லது பதினைந்து மார்ச்.",
            "sub": "Travel date (e.g., Tomorrow, 15 March)"
        },
        LANG_TELUGU: {
            "text": "ప్రయాణం ఏ తేదీన చేయాలనుకుంటున్నారు? (ఉదాహరణ: రేపు, 15 మార్చి)",
            "speech": "ధన్యవాదాలు! ప్రయాణం ఏ తేదీన చేయాలనుకుంటున్నారు? ఉదాహరణకు రేపు లేదా పదిహేను మార్చి.",
            "sub": "Travel date (e.g., Tomorrow, 15 March)"
        },
    },

    "TRAIN_PASSENGERS": {
        LANG_HINDI: {
            "text": "कुल कितने यात्री यात्रा करेंगे? जैसे: 1 व्यक्ति, 2 लोग, या 4 लोग?",
            "speech": "कुल कितने यात्री यात्रा करेंगे? जैसे एक व्यक्ति, दो लोग, या चार लोग?",
            "sub": "How many passengers? (e.g., 1, 2, or 4 passengers)"
        },
        LANG_ENGLISH: {
            "text": "How many passengers will be traveling? (e.g., 1, 2, or 4 passengers)",
            "speech": "How many passengers will be traveling? For example, 1, 2, or 4 passengers.",
            "sub": "Number of passengers"
        },
        LANG_HINGLISH: {
            "text": "Kitne passengers travel karenge? Jaise: 1, 2, ya 4 log?",
            "speech": "कितने पैसेंजर ट्रेवल करेंगे? जैसे एक, दो, या चार लोग?",
            "sub": "Number of passengers"
        },
        LANG_TAMIL: {
            "text": "எத்தனை பயணிகள் பயணம் செய்வார்கள்? (உதாரணம்: 1, 2, அல்லது 4 பேர்)",
            "speech": "எத்தனை பயணிகள் பயணம் செய்வார்கள்? உதாரணம் ஒன்று, இரண்டு, அல்லது நான்கு பேர்.",
            "sub": "Number of passengers"
        },
        LANG_TELUGU: {
            "text": "ఎంతమంది ప్రయాణికులు ప్రయాణిస్తారు? (ఉదాహరణ: 1, 2, లేదా 4 మంది)",
            "speech": "ఎంతమంది ప్రయాణికులు ప్రయాణిస్తారు? ఉదాహరణకు ఒకటి, రెండు, లేదా నలుగురు.",
            "sub": "Number of passengers"
        },
    },

    "TRAIN_CLASS": {
        LANG_HINDI: {
            "text": "आपकी पसंदीदा क्लास कौन सी है? जैसे: Sleeper (कम खर्च में), 3A AC (वातानुकूलित और आरामदायक), 2A AC, या Chair Car?",
            "speech": "आपकी पसंदीदा क्लास कौन सी है? जैसे स्लीपर, थ्री एसी, टू एसी, या चेयर कार?",
            "sub": "Preferred class: Sleeper, 3A AC, 2A AC, or Chair Car"
        },
        LANG_ENGLISH: {
            "text": "What is your preferred class? (Sleeper - budget friendly, 3A AC - comfortable AC, 2A AC, or Chair Car)?",
            "speech": "What is your preferred class? Sleeper for budget, 3A AC for comfort, 2A AC, or Chair Car?",
            "sub": "Preferred class: Sleeper, 3A, 2A, Chair Car"
        },
        LANG_HINGLISH: {
            "text": "Aapki preferred class kaun si hai? Sleeper (budget), 3A AC (comfortable), 2A AC, ya Chair Car?",
            "speech": "आपकी प्रेफर्ड क्लास कौन सी है? स्लीपर, थ्री एसी, या चेयर कार?",
            "sub": "Preferred class: Sleeper, 3A AC, Chair Car"
        },
        LANG_TAMIL: {
            "text": "நீங்கள் விரும்பும் வகுப்பு எது? Sleeper, 3A AC, 2A AC, அல்லது Chair Car?",
            "speech": "நீங்கள் விரும்பும் வகுப்பு எது? ஸ்லீப்பர், த்ரீ ஏசி, அல்லது சேர் கார்?",
            "sub": "Preferred class: Sleeper, 3A AC, Chair Car"
        },
        LANG_TELUGU: {
            "text": "మీరు ఏ తరగతిని ఇష్టపడతారు? Sleeper (స్లీపర్), 3A AC (త్రీ ఏసీ), 2A AC, లేదా Chair Car?",
            "speech": "మీరు ఏ తరగతిని ఇష్టపడతారు? స్లీపర్, త్రీ ఏసీ, లేదా చైర్ కార్?",
            "sub": "Preferred class: Sleeper, 3A AC, Chair Car"
        },
    },

    "TRAIN_PREFERENCE": {
        LANG_HINDI: {
            "text": "कोई विशेष सीट पसंद है? जैसे: Lower Berth (नीचे की सीट), Window Seat (खिड़की वाली), या कोई भी चलेगी?",
            "speech": "कोई खास सीट पसंद है? जैसे लोअर बर्थ, विंडो सीट, या कोई भी?",
            "sub": "Any seat preference? (e.g., Lower Berth, Window Seat, No preference)"
        },
        LANG_ENGLISH: {
            "text": "Do you have any seat preference? (e.g., Lower Berth, Window Seat, or No preference)?",
            "speech": "Do you have any seat preference? For example, Lower Berth, Window Seat, or No preference.",
            "sub": "Seat preference (Lower Berth, Window Seat, etc.)"
        },
        LANG_HINGLISH: {
            "text": "Koi seat preference hai? Jaise: Lower Berth, Window Seat, ya No preference?",
            "speech": "कोई सीट प्रेफरेंस है? जैसे लोअर बर्थ, विंडो सीट, या कोई भी?",
            "sub": "Seat preference: Lower Berth, Window, Any"
        },
        LANG_TAMIL: {
            "text": "ஏதேனும் இருக்கை விருப்பம் உள்ளதா? (உதாரணம்: Lower Berth, Window Seat, அல்லது எதுவாகினும்)?",
            "speech": "ஏதேனும் இருக்கை விருப்பம் உள்ளதா? உதாரணம் லோயர் பெர்த், அல்லது விண்டோ சீட்.",
            "sub": "Seat preference (Lower Berth, Window Seat, etc.)"
        },
        LANG_TELUGU: {
            "text": "ఏదైనా సీటు ప్రాధాన్యత ఉందా? (ఉదాహరణ: Lower Berth, Window Seat, లేదా ఏదైనా పర్వాలేదా)?",
            "speech": "ఏదైనా సీటు ప్రాధాన్యత ఉందా? ఉదాహరణకు లోయర్ బెర్త్, లేదా విండో సీట్.",
            "sub": "Seat preference (Lower Berth, Window Seat, etc.)"
        },
    },
    "INIT_UNKNOWN": {
        LANG_HINDI: {
            "text": "हम समझ नहीं पाए। कृपया कहें: 'NEET form bharna hai', 'Income certificate banana hai', या 'Caste certificate banana hai'.",
            "speech": "हम समझ नहीं पाए। कृपया कहें: नीट फॉर्म भरना है, आय प्रमाण पत्र बनाना है, या जाति प्रमाण पत्र बनाना है।",
            "sub": "Could not understand. Please say: 'NEET form', 'Income Certificate', or 'Caste Certificate'."
        },
        LANG_ENGLISH: {
            "text": "I didn't quite catch that. Please say: 'Apply for NEET', 'Income Certificate', or 'Caste Certificate'.",
            "speech": "I didn't quite catch that. Please say: Apply for NEET, Income Certificate, or Caste Certificate.",
            "sub": "Please specify: NEET exam, Income certificate, or Caste certificate."
        },
        LANG_HINGLISH: {
            "text": "Hum samajh nahi paaye. Kripya kahein: 'NEET form bharna hai', 'Income certificate banana hai', ya 'Caste certificate'.",
            "speech": "हम समझ नहीं पाए। कृपया कहें: नीट फॉर्म भरना है, इनकम सर्टिफिकेट, या कास्ट सर्टिफिकेट बनाना है।",
            "sub": "Please say: 'NEET form', 'Income certificate', or 'Caste certificate'."
        },
        LANG_TAMIL: {
            "text": "புரியவில்லை. தயவுசெய்து கூறவும்: 'NEET விண்ணப்பம்', 'வருமான சான்றிதழ்', அல்லது 'சாதி சான்றிதழ்'.",
            "speech": "புரியவில்லை. தயவுசெய்து கூறவும்: நீட் விண்ணப்பம், வருமான சான்றிதழ், அல்லது சாதி சான்றிதழ்.",
            "sub": "Please say: 'NEET application', 'Income Certificate', or 'Community Certificate'."
        },
        LANG_TELUGU: {
            "text": "అర్థం కాలేదు. దయచేసి చెప్పండి: 'NEET దరఖాస్తు', 'ఆదాయ ధృవీకరణ పత్రం', లేదా 'కుల ధృవీకరణ పత్రం'.",
            "speech": "అర్థం కాలేదు. దయచేసి చెప్పండి: నీట్ దరఖాస్తు, ఆదాయ ధృవీకరణ పత్రం, లేదా కుల ధృవీకరణ పత్రం.",
            "sub": "Please say: 'NEET application', 'Income Certificate', or 'Caste Certificate'."
        },
    },

    # NEET Flow
    "NEET_START": {
        LANG_HINDI: {
            "text": "बहुत बढ़िया! NEET 2026 एप्लीकेशन फॉर्म शुरू करते हैं। आपका पूरा नाम क्या है?",
            "speech": "बहुत बढ़िया! नीट 2026 फॉर्म शुरू करते हैं। आपका पूरा नाम क्या है?",
            "sub": "Great! Starting NEET 2026 form. What is your full name?"
        },
        LANG_ENGLISH: {
            "text": "Great! Starting NEET 2026 application form. What is your full name?",
            "speech": "Great! Starting NEET 2026 application form. What is your full name?",
            "sub": "What is your full name?"
        },
        LANG_HINGLISH: {
            "text": "Bahut badhiya! NEET 2026 form shuru karte hain. Aapka poora naam kya hai?",
            "speech": "बहुत बढ़िया! नीट 2026 फॉर्म शुरू करते हैं। आपका पूरा नाम क्या है?",
            "sub": "What is your full name?"
        },
        LANG_TAMIL: {
            "text": "சிறப்பு! NEET 2026 விண்ணப்பத்தைத் தொடங்குகிறோம். உங்கள் முழுப் பெயர் என்ன?",
            "speech": "சிறப்பு! நீட் 2026 விண்ணப்பத்தைத் தொடங்குகிறோம். உங்கள் முழுப் பெயர் என்ன?",
            "sub": "Great! Starting NEET 2026. What is your full name?"
        },
        LANG_TELUGU: {
            "text": "చాలా బాగుంది! NEET 2026 దరఖాస్తు ప్రారంభిస్తున్నాం. మీ పూర్తి పేరు ఏమిటి?",
            "speech": "చాలా బాగుంది! నీట్ 2026 దరఖాస్తు ప్రారంభిస్తున్నాం. మీ పూర్తి పేరు ఏమిటి?",
            "sub": "Great! Starting NEET 2026. What is your full name?"
        },
    },

    "NEET_DOB": {
        LANG_HINDI: {
            "text": "आपकी जन्म तिथि (Date of Birth) क्या है? जैसे: '15 August 2004' या उम्र बताएं।",
            "speech": "धन्यवाद! आपकी जन्म तिथि या उम्र क्या है? जैसे पंद्रह अगस्त दो हज़ार चार।",
            "sub": "What is your Date of Birth or age?"
        },
        LANG_ENGLISH: {
            "text": "What is your Date of Birth or age? (e.g., '15 August 2004')",
            "speech": "Thank you. What is your Date of Birth or age? For example, 15 August 2004.",
            "sub": "e.g., 15 August 2004"
        },
        LANG_HINGLISH: {
            "text": "Aapki Date of Birth ya umar kya hai? Jaise: '15 August 2004'.",
            "speech": "आपकी डेट ऑफ बर्थ या उम्र क्या है? जैसे पंद्रह अगस्त दो हज़ार चार।",
            "sub": "What is your Date of Birth or age?"
        },
        LANG_TAMIL: {
            "text": "உங்கள் பிறந்த தேதி என்ன? (உதாரணம்: 15 ஆகஸ்ட் 2004)",
            "speech": "நன்றி! உங்கள் பிறந்த தேதி என்ன? உதாரணம் பதினைந்து ஆகஸ்ட் இரண்டு ஆயிரம் நான்கு.",
            "sub": "What is your Date of Birth?"
        },
        LANG_TELUGU: {
            "text": "మీ పుట్టిన తేదీ ఏమిటి? (ఉదాహరణ: 15 ఆగస్టు 2004)",
            "speech": "ధన్యవాదాలు! మీ పుట్టిన తేదీ ఏమిటి? ఉదాహరణకు పదిహేను ఆగస్టు రెండు వేల నాలుగు.",
            "sub": "What is your Date of Birth?"
        },
    },

    "NEET_GENDER": {
        LANG_HINDI: {
            "text": "आपका जेंडर (Gender) क्या है? पुरुष (Male), महिला (Female), या अन्य (Other)?",
            "speech": "आपका जेंडर क्या है? पुरुष, महिला, या अन्य?",
            "sub": "Gender: Male, Female, or Other?"
        },
        LANG_ENGLISH: {
            "text": "What is your Gender? (Male, Female, or Other)",
            "speech": "What is your Gender? Male, Female, or Other?",
            "sub": "Male, Female, or Other"
        },
        LANG_HINGLISH: {
            "text": "Aapka gender kya hai? Male, Female, ya Other?",
            "speech": "आपका जेंडर क्या है? मेल, फीमेल, या अदर?",
            "sub": "Male, Female, or Other"
        },
        LANG_TAMIL: {
            "text": "உங்கள் பாலினம் என்ன? ஆண் (Male), பெண் (Female), அல்லது பிற (Other)?",
            "speech": "உங்கள் பாலினம் என்ன? ஆண், பெண், அல்லது பிற?",
            "sub": "Gender: Male, Female, or Other?"
        },
        LANG_TELUGU: {
            "text": "మీ లింగం (Gender) ఏమిటి? పురుషుడు (Male), స్త్రీ (Female), లేదా ఇతరులు?",
            "speech": "మీ లింగం ఏమిటి? పురుషుడు, స్త్రీ, లేదా ఇతరులు?",
            "sub": "Gender: Male, Female, or Other?"
        },
    },

    "NEET_CATEGORY": {
        LANG_HINDI: {
            "text": "आपकी आरक्षण श्रेणी (Category) क्या है? जैसे: General (सामान्य), OBC (अन्य पिछड़ा वर्ग), SC, ST, या EWS (आर्थिक रूप से कमज़ोर)?",
            "speech": "आपकी आरक्षण श्रेणी क्या है? जैसे जनरल, ओबीसी, एससी, एसटी, या ईडब्ल्यूएस?",
            "sub": "Reservation Category: General, OBC, SC, ST, or EWS"
        },
        LANG_ENGLISH: {
            "text": "What is your reservation Category? (General, OBC, SC, ST, or EWS)?",
            "speech": "What is your reservation Category? General, OBC, SC, ST, or EWS?",
            "sub": "Category: General, OBC, SC, ST, EWS"
        },
        LANG_HINGLISH: {
            "text": "Aapki reservation category kya hai? Jaise General, OBC, SC, ST, ya EWS?",
            "speech": "आपकी आरक्षण केटेगरी क्या है? जैसे जनरल, ओबीसी, एससी, एसटी, या ईडब्ल्यूएस?",
            "sub": "Category: General, OBC, SC, ST, EWS"
        },
        LANG_TAMIL: {
            "text": "உங்கள் இடஒதுக்கீடு பிரிவு என்ன? General (பொது), OBC (பிற்படுத்தப்பட்டோர்), SC, ST, அல்லது EWS?",
            "speech": "உங்கள் இடஒதுக்கீடு பிரிவு என்ன? ஜெனரல், ஓபிசி, எஸ்சி, எஸ்டி, அல்லது ஈடபிள்யூஎஸ்?",
            "sub": "Reservation Category: General, OBC, SC, ST, EWS"
        },
        LANG_TELUGU: {
            "text": "మీ రిజర్వేషన్ వర్గం (Category) ఏది? General (జనరల్), OBC (బీసీ), SC, ST, లేదా EWS?",
            "speech": "మీ రిజర్వేషన్ వర్గం ఏమిటి? జనరల్, ఓబీసీ, ఎస్సీ, ఎస్టీ, లేదా ఈడబ్ల్యూఎస్?",
            "sub": "Reservation Category: General, OBC, SC, ST, EWS"
        },
    },

    "NEET_STATE": {
        LANG_HINDI: {
            "text": "आप किस राज्य (Domicile State) के मूल निवासी हैं? जहां का स्थायी निवास प्रमाण पत्र है। जैसे: उत्तर प्रदेश, बिहार, दिल्ली, या राजस्थान।",
            "speech": "आप किस राज्य के मूल निवासी हैं? जैसे उत्तर प्रदेश, बिहार, राजस्थान, या दिल्ली।",
            "sub": "Which State are you a permanent resident (domicile) of?"
        },
        LANG_ENGLISH: {
            "text": "Which is your Domicile State where you permanently reside? (e.g., Uttar Pradesh, Bihar, Delhi, Maharashtra)",
            "speech": "Which is your domicile state where you permanently reside? For example, Uttar Pradesh, Bihar, Maharashtra, or Delhi.",
            "sub": "Domicile State (State of permanent residence)"
        },
        LANG_HINGLISH: {
            "text": "Aap kis State ke mool niwasi (Domicile State) hain? Jaise: UP, Bihar, Delhi, Rajasthan.",
            "speech": "आप किस राज्य के मूल निवासी हैं? जैसे उत्तर प्रदेश, बिहार, या दिल्ली।",
            "sub": "Which is your domicile state?"
        },
        LANG_TAMIL: {
            "text": "நீங்கள் எந்த மாநிலத்தின் இருப்பிடச் சான்றிதழ் வைத்துள்ளீர்கள்? (உதாரணம்: தமிழ்நாடு, கேரளா, உ.பி.)",
            "speech": "நீங்கள் எந்த மாநிலத்தின் இருப்பிடச் சான்றிதழ் வைத்துள்ளீர்கள்? உதாரணம் தமிழ்நாடு, அல்லது கேரளா.",
            "sub": "Domicile State (State of permanent residence)"
        },
        LANG_TELUGU: {
            "text": "మీ స్థానిక నివాస రాష్ట్రం (Domicile State) ఏది? (ఉదాహరణ: ఆంధ్రప్రదేశ్, తెలంగాణ, మొదలైనవి)",
            "speech": "మీ నివాస రాష్ట్రం ఏది? ఉదాహరణకు ఆంధ్రప్రదేశ్ లేదా తెలంగాణ.",
            "sub": "Domicile State (State of permanent residence)"
        },
    },

    "COMMON_PHONE": {
        LANG_HINDI: {
            "text": "आपका 10 अंकों का मोबाइल नंबर क्या है? साफ़-साफ़ बोलें।",
            "speech": "धन्यवाद! आपका 10 अंकों का मोबाइल नंबर क्या है? साफ़-साफ़ बोलें।",
            "sub": "What is your 10-digit mobile number?"
        },
        LANG_ENGLISH: {
            "text": "What is your 10-digit Mobile Number? Speak clearly.",
            "speech": "Thank you! What is your 10 digit mobile number? Please speak clearly.",
            "sub": "10-digit mobile number"
        },
        LANG_HINGLISH: {
            "text": "Aapka 10 digits ka Mobile Number kya hai? Saaf-saaf bolein.",
            "speech": "धन्यवाद! आपका दस अंकों का मोबाइल नंबर क्या है? साफ़-साफ़ बोलें।",
            "sub": "10-digit mobile number"
        },
        LANG_TAMIL: {
            "text": "உங்கள் 10 இலக்க மொபைல் எண் என்ன? தெளிவாகக் கூறவும்.",
            "speech": "நன்றி! உங்கள் பத்து இலக்க மொபைல் எண் என்ன? தெளிவாகக் கூறவும்.",
            "sub": "10-digit mobile number"
        },
        LANG_TELUGU: {
            "text": "మీ 10 అంకెల మొబైల్ నంబర్ ఏమిటి? స్పష్టంగా చెప్పండి.",
            "speech": "ధన్యవాదాలు! మీ పది అంకెల మొబైల్ నంబర్ ఏమిటి? స్పష్టంగా చెప్పండి.",
            "sub": "10-digit mobile number"
        },
    },

    # Income Certificate Flow
    "INC_START": {
        LANG_HINDI: {
            "text": "बहुत बढ़िया! आय प्रमाण पत्र (Income Certificate) आवेदन शुरू करते हैं। आवेदक का पूरा नाम क्या है?",
            "speech": "बहुत बढ़िया! आय प्रमाण पत्र आवेदन शुरू करते हैं। आवेदक का पूरा नाम क्या है?",
            "sub": "Starting Income Certificate application. Applicant full name?"
        },
        LANG_ENGLISH: {
            "text": "Great! Starting Income Certificate application. What is the applicant's full name?",
            "speech": "Great! Starting Income Certificate application. What is the applicant's full name?",
            "sub": "Applicant Full Name"
        },
        LANG_HINGLISH: {
            "text": "Bahut badhiya! Income Certificate apply karte hain. Applicant ka poora naam kya hai?",
            "speech": "बहुत बढ़िया! इनकम सर्टिफिकेट अप्लाई करते हैं। आवेदक का पूरा नाम क्या है?",
            "sub": "Applicant Full Name"
        },
        LANG_TAMIL: {
            "text": "சிறப்பு! வருமான சான்றிதழ் விண்ணப்பத்தைத் தொடங்குகிறோம். விண்ணப்பதாரரின் முழுப் பெயர் என்ன?",
            "speech": "சிறப்பு! வருமான சான்றிதழ் விண்ணப்பத்தைத் தொடங்குகிறோம். விண்ணப்பதாரரின் முழுப் பெயர் என்ன?",
            "sub": "Applicant Full Name"
        },
        LANG_TELUGU: {
            "text": "చాలా బాగుంది! ఆదాయ ధృవీకరణ పత్రం దరఖాస్తు ప్రారంభిస్తున్నాం. దరఖాస్తుదారు పూర్తి పేరు ఏమిటి?",
            "speech": "చాలా బాగుంది! ఆదాయ ధృవీకరణ పత్రం దరఖాస్తు ప్రారంభిస్తున్నాం. దరఖాస్తుదారు పూర్తి పేరు ఏమిటి?",
            "sub": "Applicant Full Name"
        },
    },

    "INC_FATHER": {
        LANG_HINDI: {
            "text": "पिता या पति (Father / Husband) का पूरा नाम क्या है?",
            "speech": "धन्यवाद! पिता या पति का नाम क्या है?",
            "sub": "Father's or Husband's Full Name"
        },
        LANG_ENGLISH: {
            "text": "What is your Father's or Husband's full name?",
            "speech": "Thank you! What is your Father's or Husband's full name?",
            "sub": "Father's or Husband's name"
        },
        LANG_HINGLISH: {
            "text": "Father ya Husband ka poora naam kya hai?",
            "speech": "धन्यवाद! पिता या पति का नाम क्या है?",
            "sub": "Father's or Husband's name"
        },
        LANG_TAMIL: {
            "text": "தந்தை அல்லது கணவரின் முழுப் பெயர் என்ன?",
            "speech": "நன்றி! தந்தை அல்லது கணவரின் முழுப் பெயர் என்ன?",
            "sub": "Father's or Husband's name"
        },
        LANG_TELUGU: {
            "text": "తండ్రి లేదా భర్త పూర్తి పేరు ఏమిటి?",
            "speech": "ధన్యవాదాలు! తండ్రి లేదా భర్త పూర్తి పేరు ఏమిటి?",
            "sub": "Father's or Husband's name"
        },
    },

    "INC_INCOME": {
        LANG_HINDI: {
            "text": "पूरे परिवार की कुल वार्षिक आय (Annual Family Income) लगभग कितनी है? जैसे: '60,000' या 'एक लाख बीस हज़ार' बोलें।",
            "speech": "वार्षिक पारिवारिक आय लगभग कितनी है? जैसे साठ हज़ार या एक लाख बीस हज़ार।",
            "sub": "Annual Family Income in Rupees (e.g. 60,000 or 1,20,000)"
        },
        LANG_ENGLISH: {
            "text": "What is your approximate total Annual Family Income in Rupees? (e.g., 60,000 or 1,20,000)",
            "speech": "What is your approximate Annual Family Income in Rupees? For example, 60,000 or 1,20,000.",
            "sub": "Annual Family Income (₹)"
        },
        LANG_HINGLISH: {
            "text": "Annual Family Income lagbhag kitni hai? Jaise: 60,000 ya 1,20,000 rupaye.",
            "speech": "एनुअल फैमिली इनकम लगभग कितनी है? जैसे साठ हज़ार या एक लाख बीस हज़ार।",
            "sub": "Annual Family Income"
        },
        LANG_TAMIL: {
            "text": "குடும்பத்தின் மொத்த ஆண்டு வருமானம் தோராயமாக எவ்வளவு? (உதாரணம்: 60,000 அல்லது 1,20,000 ரூபாய்)",
            "speech": "ஆண்டு குடும்ப வருமானம் எவ்வளவு? உதாரணம் அறுபதாயிரம் அல்லது ஒரு லட்சத்து இருபதாயிரம் ரூபாய்.",
            "sub": "Annual Family Income in Rupees"
        },
        LANG_TELUGU: {
            "text": "మీ కుటుంబ మొత్తం వార్షిక ఆదాయం సుమారు ఎంత? (ఉదాహరణ: 60,000 లేదా 1,20,000 రూపాయలు)",
            "speech": "వార్షిక కుటుంబ ఆదాయం ఎంత? ఉదాహరణకు అరవై వేలు లేదా లక్షా ఇరవై వేల రూపాయలు.",
            "sub": "Annual Family Income in Rupees"
        },
    },

    "INC_OCCUPATION": {
        LANG_HINDI: {
            "text": "परिवार की आजीविका या व्यवसाय क्या है? जैसे: कृषि (Agriculture), दैनिक मजदूरी, दुकान, या प्राइवेट नौकरी?",
            "speech": "आय का मुख्य साधन या व्यवसाय क्या है? जैसे कृषि, मजदूरी, दुकान, या नौकरी?",
            "sub": "Primary Occupation / Source of Livelihood"
        },
        LANG_ENGLISH: {
            "text": "What is the primary family Occupation or livelihood? (e.g., Agriculture, Daily Wage, Business, Job)",
            "speech": "What is your primary occupation? For example, Agriculture, Daily Wage, Business, or Job.",
            "sub": "Primary Occupation"
        },
        LANG_HINGLISH: {
            "text": "Family ki occupation ya kamai ka sadhan kya hai? Jaise: Agriculture, Majdoori, Dukan, ya Job.",
            "speech": "परिवार की कमाई का साधन क्या है? जैसे खेती, मजदूरी, दुकान, या नौकरी।",
            "sub": "Primary Occupation"
        },
        LANG_TAMIL: {
            "text": "குடும்பத்தின் முக்கிய தொழில் என்ன? (உதாரணம்: விவசாயம், கூலி வேலை, வணிகம், அல்லது வேலை)",
            "speech": "முக்கிய தொழில் என்ன? உதாரணம் விவசாயம், கூலி வேலை, அல்லது வணிகம்.",
            "sub": "Primary Occupation"
        },
        LANG_TELUGU: {
            "text": "జీవనోపాధికి ప్రధాన వృత్తి ఏమిటి? (ఉదాహరణ: వ్యవసాయం, కూలి పని, వ్యాపారం, లేదా ఉద్యోగం)",
            "speech": "ప్రధాన వృత్తి ఏమిటి? ఉదాహరణకు వ్యవసాయం, కూలి పని, లేదా వ్యాపారం.",
            "sub": "Primary Occupation"
        },
    },

    "INC_DISTRICT": {
        LANG_HINDI: {
            "text": "आपका जिला और राज्य कौन सा है? जैसे: 'वाराणसी, उत्तर प्रदेश' या 'पटना, बिहार'।",
            "speech": "आपका जिला और राज्य कौन सा है? जैसे वाराणसी, उत्तर प्रदेश।",
            "sub": "District and State of residence"
        },
        LANG_ENGLISH: {
            "text": "What is your District and State of residence? (e.g., Varanasi, Uttar Pradesh)",
            "speech": "What is your District and State of residence? For example, Varanasi, Uttar Pradesh.",
            "sub": "District and State"
        },
        LANG_HINGLISH: {
            "text": "Aapka District aur State kaun sa hai? Jaise: 'Varanasi, UP' ya 'Patna, Bihar'.",
            "speech": "आपका जिला और राज्य कौन सा है? जैसे वाराणसी, उत्तर प्रदेश।",
            "sub": "District and State"
        },
        LANG_TAMIL: {
            "text": "உங்கள் மாவட்டம் மற்றும் மாநிலம் எது? (உதாரணம்: மதுரை, தமிழ்நாடு)",
            "speech": "உங்கள் மாவட்டம் மற்றும் மாநிலம் எது? உதாரணம் மதுரை, தமிழ்நாடு.",
            "sub": "District and State"
        },
        LANG_TELUGU: {
            "text": "మీ జిల్లా మరియు రాష్ట్రం ఏది? (ఉదాహరణ: గుంటూరు, ఆంధ్రప్రదేశ్)",
            "speech": "మీ జిల్లా మరియు రాష్ట్రం ఏది? ఉదాహరణకు గుంటూరు, ఆంధ్రప్రదేశ్.",
            "sub": "District and State"
        },
    },

    # Caste Certificate Flow
    "CAS_START": {
        LANG_HINDI: {
            "text": "बहुत बढ़िया! जाति प्रमाण पत्र (Caste Certificate) आवेदन शुरू करते हैं। आवेदक का पूरा नाम क्या है?",
            "speech": "बहुत बढ़िया! जाति प्रमाण पत्र आवेदन शुरू करते हैं। आवेदक का पूरा नाम क्या है?",
            "sub": "Starting Caste Certificate. What is applicant's full name?"
        },
        LANG_ENGLISH: {
            "text": "Great! Starting Caste Certificate application. What is the applicant's full name?",
            "speech": "Great! Starting Caste Certificate application. What is the applicant's full name?",
            "sub": "Applicant Full Name"
        },
        LANG_HINGLISH: {
            "text": "Bahut badhiya! Caste Certificate form shuru karte hain. Applicant ka poora naam kya hai?",
            "speech": "बहुत बढ़िया! कास्ट सर्टिफिकेट फॉर्म शुरू करते हैं। आवेदक का पूरा नाम क्या है?",
            "sub": "Applicant Full Name"
        },
        LANG_TAMIL: {
            "text": "சிறப்பு! சாதி சான்றிதழ் (Community Certificate) விண்ணப்பத்தைத் தொடங்குகிறோம். விண்ணப்பதாரரின் முழுப் பெயர் என்ன?",
            "speech": "சிறப்பு! சாதி சான்றிதழ் விண்ணப்பத்தைத் தொடங்குகிறோம். விண்ணப்பதாரரின் முழுப் பெயர் என்ன?",
            "sub": "Applicant Full Name"
        },
        LANG_TELUGU: {
            "text": "చాలా బాగుంది! కుల ధృవీకరణ పత్రం (Caste Certificate) దరఖాస్తు ప్రారంభిస్తున్నాం. దరఖాస్తుదారు పూర్తి పేరు ఏమిటి?",
            "speech": "చాలా బాగుంది! కుల ధృవీకరణ పత్రం దరఖాస్తు ప్రారంభిస్తున్నాం. దరఖాస్తుదారు పూర్తి పేరు ఏమిటి?",
            "sub": "Applicant Full Name"
        },
    },

    "CAS_FATHER": {
        LANG_HINDI: {
            "text": "पिता या संरक्षक (Father / Guardian) का पूरा नाम क्या है?",
            "speech": "धन्यवाद! पिता या संरक्षक का नाम क्या है?",
            "sub": "Father's or Guardian's Name"
        },
        LANG_ENGLISH: {
            "text": "What is your Father's or Guardian's full name?",
            "speech": "Thank you! What is your Father's or Guardian's full name?",
            "sub": "Father's Name"
        },
        LANG_HINGLISH: {
            "text": "Father ya Guardian ka poora naam kya hai?",
            "speech": "धन्यवाद! पिता या गार्जियन का नाम क्या है?",
            "sub": "Father's Name"
        },
        LANG_TAMIL: {
            "text": "தந்தையின் முழுப் பெயர் என்ன?",
            "speech": "நன்றி! தந்தையின் முழுப் பெயர் என்ன?",
            "sub": "Father's Name"
        },
        LANG_TELUGU: {
            "text": "తండ్రి పూర్తి పేరు ఏమిటి?",
            "speech": "ధన్యవాదాలు! తండ్రి పూర్తి పేరు ఏమిటి?",
            "sub": "Father's Name"
        },
    },

    "CAS_CATEGORY": {
        LANG_HINDI: {
            "text": "आपकी मूल आरक्षण श्रेणी क्या है? जैसे: SC (अनुसूचित जाति), ST (अनुसूचित जनजाति), OBC (अन्य पिछड़ा वर्ग), या General?",
            "speech": "आपकी मूल श्रेणी क्या है? जैसे एससी, एसटी, या ओबीसी?",
            "sub": "Primary Reservation Category (SC, ST, OBC, General)"
        },
        LANG_ENGLISH: {
            "text": "What is your reservation Category? (SC, ST, OBC, or General)?",
            "speech": "What is your category? SC, ST, or OBC?",
            "sub": "Category: SC, ST, OBC, General"
        },
        LANG_HINGLISH: {
            "text": "Aapki main category kya hai? SC, ST, ya OBC?",
            "speech": "आपकी मेन केटेगरी क्या है? एससी, एसटी, या ओबीसी?",
            "sub": "Category (SC, ST, OBC)"
        },
        LANG_TAMIL: {
            "text": "உங்கள் முக்கிய பிரிவு என்ன? SC, ST, அல்லது OBC (BC / MBC)?",
            "speech": "உங்கள் முக்கிய பிரிவு என்ன? எஸ்சி, எஸ்டி, அல்லது ஓபிசி?",
            "sub": "Category: SC, ST, OBC"
        },
        LANG_TELUGU: {
            "text": "మీ ప్రధాన రిజర్వేషన్ వర్గం ఏది? SC, ST, లేదా OBC (BC)?",
            "speech": "మీ ప్రధాన వర్గం ఏది? ఎస్సీ, ఎస్టీ, లేదా ఓబీసీ?",
            "sub": "Category: SC, ST, OBC"
        },
    },

    "CAS_SUBCASTE": {
        LANG_HINDI: {
            "text": "आपकी उप-जाति या समुदाय (Sub-Caste) का नाम क्या है? जैसे: Yadav, Kurmi, Jatav, Meena, पटेल, आदि।",
            "speech": "आपकी उप-जाति या समुदाय का नाम क्या है? जैसे यादव, जाटव, या पटेल।",
            "sub": "Sub-Caste / Community Name (e.g. Yadav, Kurmi, Jatav, etc.)"
        },
        LANG_ENGLISH: {
            "text": "What is your specific Sub-Caste or Community name? (e.g., Yadav, Kurmi, Meena, etc.)",
            "speech": "What is your Sub-Caste or Community name?",
            "sub": "Sub-caste / Community Name"
        },
        LANG_HINGLISH: {
            "text": "Aapki sub-caste ya community ka naam kya hai? Jaise: Yadav, Kurmi, Meena, etc.",
            "speech": "आपकी सब-कास्ट या समुदाय का नाम क्या है?",
            "sub": "Sub-Caste / Community"
        },
        LANG_TAMIL: {
            "text": "உங்கள் உட்பிரிவு அல்லது சமூகப் பெயர் என்ன? (உதாரணம்: நாடார், தேவர், முதலியன)",
            "speech": "உங்கள் உட்பிரிவு அல்லது சமூகப் பெயர் என்ன?",
            "sub": "Sub-Caste / Community Name"
        },
        LANG_TELUGU: {
            "text": "మీ ఉప-కులం లేదా సమాజం పేరు ఏమిటి? (ఉదాహరణ: కాపు, యాదవ, మాదిగ, మాల)",
            "speech": "మీ ఉప-కులం లేదా సమాజం పేరు ఏమిటి?",
            "sub": "Sub-Caste / Community Name"
        },
    },
}

def get_prompt(key: str, lang: str) -> Dict[str, str]:
    lang_key = lang if lang in LANGUAGE_META else LANG_ENGLISH
    group = PROMPTS.get(key, {})
    return group.get(lang_key, group.get(LANG_ENGLISH, group.get(LANG_HINDI, {
        "text": "Please continue.",
        "speech": "Please continue.",
        "sub": "Please continue."
    })))

def get_confirmation_prompt(field_name: str, value: str, lang: str) -> Tuple[str, str, str]:
    label = get_field_label(field_name, lang)
    eng_label = get_field_label(field_name, LANG_ENGLISH)

    if lang == LANG_ENGLISH:
        text = f"We noted your {label} as '{value}'. Is this correct? Say 'Yes' or speak the correction."
        speech = f"We noted your {label} as {value}. Is this correct? Say Yes or tell the correction."
        sub = f"Confirm {eng_label}: '{value}'"
    elif lang == LANG_TAMIL:
        text = f"உங்கள் {label} '{value}' என்று பதிவு செய்யப்பட்டுள்ளது. இது சரியா? 'ஆம்' அல்லது திருத்தத்தைக் கூறவும்."
        speech = f"உங்கள் {label} {value} என்று பதிவு செய்யப்பட்டுள்ளது. இது சரியா? ஆம் என்று கூறவும்."
        sub = f"Confirm {eng_label}: '{value}'"
    elif lang == LANG_TELUGU:
        text = f"మీ {label} '{value}' గా నమోదు చేయబడింది. ఇది సరైనదేనా? 'అవును' లేదా సరిచేయండి."
        speech = f"మీ {label} {value} గా నమోదు చేయబడింది. ఇది సరైనదేనా? అవును అని చెప్పండి."
        sub = f"Confirm {eng_label}: '{value}'"
    elif lang == LANG_HINGLISH:
        text = f"Aapka {label} humne '{value}' note kiya hai. Kya yeh sahi hai? Bolie 'Haan' ya correction batayein."
        speech = f"आपका {label} हमने {value} नोट किया है। क्या यह सही है? बोलिए हाँ या सुधार बताएं।"
        sub = f"Confirm {eng_label}: '{value}'"
    else: # Default Hindi
        text = f"आपका {label} हमने '{value}' दर्ज किया है। क्या यह सही है? बोलिए 'हाँ' या सुधार बताएं।"
        speech = f"आपका {label} हमने {value} दर्ज किया है। क्या यह सही है? बोलिए हाँ या सुधार बताएं।"
        sub = f"पुष्टि करें: {label} - '{value}'"

    return text, speech, sub

def get_reask_prompt(field_name: str, lang: str) -> Tuple[str, str, str]:
    label = get_field_label(field_name, lang)
    eng_label = get_field_label(field_name, LANG_ENGLISH)

    if lang == LANG_ENGLISH:
        text = f"No problem! Please tell me your correct {label} again."
        speech = f"No problem! Please tell me your correct {label} again."
        sub = f"Please state your correct {eng_label} again."
    elif lang == LANG_TAMIL:
        text = f"பரவாயில்லை! உங்கள் சரியான {label} ஐ மீண்டும் கூறவும்."
        speech = f"பரவாயில்லை! உங்கள் சரியான {label} ஐ மீண்டும் கூறவும்."
        sub = f"Please state your correct {eng_label} again."
    elif lang == LANG_TELUGU:
        text = f"పర్వాలేదు! దయచేసి మీ సరైన {label} మళ్ళీ చెప్పండి."
        speech = f"పర్వాలేదు! దయచేసి మీ సరైన {label} మళ్ళీ చెప్పండి."
        sub = f"Please state your correct {eng_label} again."
    elif lang == LANG_HINGLISH:
        text = f"Koi baat nahi! Kripya apna sahi {label} dobara batayein."
        speech = f"कोई बात नहीं! कृपया अपना सही {label} दोबारा बताएं।"
        sub = f"Please tell your correct {eng_label} again."
    else: # Hindi
        text = f"कोई बात नहीं! कृपया अपना सही {label} दोबारा बोलें।"
        speech = f"कोई बात नहीं! कृपया अपना सही {label} दोबारा बोलें।"
        sub = f"कृपया अपना सही {label} दोबारा बताएं।"

    return text, speech, sub

# Language Switch Detection
LANGUAGE_SWITCH_PATTERNS = [
    (LANG_HINDI, [
        "hindi mein baat karo", "hindi mein bolo", "hindi please", "speak in hindi",
        "talk in hindi", "hindi me bolo", "hindi", "हिंदी में बात करो", "हिंदी में बोलो", "हिंदी"
    ]),
    (LANG_ENGLISH, [
        "english please", "speak in english", "talk in english", "change to english",
        "switch to english", "english", "speak english"
    ]),
    (LANG_HINGLISH, [
        "hinglish mein bolo", "hinglish please", "hinglish mein baat karo", "hinglish"
    ]),
    (LANG_TAMIL, [
        "tamil la pesunga", "tamilil pesavum", "tamil please", "speak in tamil",
        "tamil", "தமிழில் பேசுங்கள்", "தமிழ்"
    ]),
    (LANG_TELUGU, [
        "telugu lo matladandi", "telugulo matladu", "telugu please", "speak in telugu",
        "telugu", "తెలుగులో మాట్లాడండి", "తెలుగు"
    ]),
]

def detect_language_switch(text: str) -> Optional[str]:
    cleaned = text.lower().strip()
    for lang_code, patterns in LANGUAGE_SWITCH_PATTERNS:
        if any(p in cleaned for p in patterns):
            return lang_code
    return None

SWITCH_ACK = {
    LANG_HINDI: "भाषा हिंदी में बदल दी गई है। ",
    LANG_ENGLISH: "Language switched to English. ",
    LANG_HINGLISH: "Language Hinglish mein change ho gayi hai. ",
    LANG_TAMIL: "மொழி தமிழுக்கு மாற்றப்பட்டது. ",
    LANG_TELUGU: "భాష తెలుగులోకి మార్చబడింది. ",
}

def get_question_for_state(state: str, form_type: Optional[str], pending: Optional[str], lang: str) -> Tuple[str, str, str]:
    ack = SWITCH_ACK.get(lang, "")

    state_prompt_map = {
        "INIT": "INIT_UNKNOWN",
        "COLLECTING_NAME": "NEET_START",
        "COLLECTING_DOB": "NEET_DOB",
        "COLLECTING_GENDER": "NEET_GENDER",
        "COLLECTING_CATEGORY": "NEET_CATEGORY",
        "COLLECTING_STATE": "NEET_STATE",
        "COLLECTING_PHONE": "COMMON_PHONE",
        "INC_COLLECTING_NAME": "INC_START",
        "INC_COLLECTING_FATHER": "INC_FATHER",
        "INC_COLLECTING_INCOME": "INC_INCOME",
        "INC_COLLECTING_OCCUPATION": "INC_OCCUPATION",
        "INC_COLLECTING_DISTRICT": "INC_DISTRICT",
        "INC_COLLECTING_PHONE": "COMMON_PHONE",
        "CAS_COLLECTING_NAME": "CAS_START",
        "CAS_COLLECTING_FATHER": "CAS_FATHER",
        "CAS_COLLECTING_CATEGORY": "CAS_CATEGORY",
        "CAS_COLLECTING_SUBCASTE": "CAS_SUBCASTE",
        "CAS_COLLECTING_DISTRICT": "INC_DISTRICT",
        "CAS_COLLECTING_PHONE": "COMMON_PHONE",
    }

    if state in state_prompt_map:
        p = get_prompt(state_prompt_map[state], lang)
        return ack + p["text"], ack + p["speech"], p["sub"]

    if state.startswith("CONFIRMING_") or state.startswith("INC_CONFIRM_") or state.startswith("CAS_CONFIRM_"):
        field = state.replace("CONFIRMING_", "").replace("INC_CONFIRM_", "").replace("CAS_CONFIRM_", "").lower()
        val = pending or ""
        t, s, sub = get_confirmation_prompt(field, val, lang)
        return ack + t, ack + s, sub

    # Default fallback
    p = get_prompt("INIT_UNKNOWN", lang)
    return ack + p["text"], ack + p["speech"], p["sub"]

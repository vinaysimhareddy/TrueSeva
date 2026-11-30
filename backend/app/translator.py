"""
Module: translator.py
Purpose: Convert spoken/written vernacular Indian language form fields (Hindi, Telugu, Tamil, Hinglish)
into standardized, clean English for database storage (MongoDB Atlas).
"""

import re
from typing import Dict, Any, Optional

# --- Indic Script to Roman/English Transliteration Maps ---
DEVANAGARI_MAP = {
    'अ': 'A', 'आ': 'Aa', 'इ': 'I', 'ई': 'Ee', 'उ': 'U', 'ऊ': 'Oo', 'ऋ': 'Ri',
    'ए': 'E', 'ऐ': 'Ai', 'ओ': 'O', 'औ': 'Au', 'अं': 'An', 'अः': 'Ah',
    'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'ng',
    'च': 'ch', 'छ': 'chh', 'ज': 'j', 'झ': 'jh', 'ञ': 'ny',
    'ट': 't', 'ठ': 'th', 'ड': 'd', 'ढ': 'dh', 'ण': 'n',
    'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n',
    'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh', 'म': 'm',
    'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v', 'श': 'sh', 'ष': 'sh', 'स': 's', 'ह': 'h',
    'क्ष': 'ksh', 'त्र': 'tr', 'ज्ञ': 'gy',
    'ा': 'a', 'ि': 'i', 'ी': 'ee', 'ु': 'u', 'ू': 'oo', 'ृ': 'ri',
    'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au', 'ं': 'n', '्': '', '़': ''
}

TELUGU_MAP = {
    'అ': 'A', 'ఆ': 'Aa', 'ఇ': 'I', 'ఈ': 'Ee', 'ఉ': 'U', 'ఊ': 'Oo', 'ఋ': 'Ru',
    'ఎ': 'E', 'ఏ': 'Ae', 'ఐ': 'Ai', 'ఒ': 'O', 'ఓ': 'O', 'ఔ': 'Au', 'అం': 'Am',
    'క': 'k', 'ఖ': 'kh', 'గ': 'g', 'ఘ': 'gh', 'ఙ': 'ng',
    'చ': 'ch', 'ఛ': 'chh', 'జ': 'j', 'ఝ': 'jh', 'ఞ': 'ny',
    'ట': 't', 'ఠ': 'th', 'డ': 'd', 'ఢ': 'dh', 'ణ': 'n',
    'త': 't', 'థ': 'th', 'ద': 'd', 'ధ': 'dh', 'న': 'n',
    'ప': 'p', 'ఫ': 'ph', 'బ': 'b', 'భ': 'bh', 'మ': 'm',
    'య': 'y', 'ర': 'r', 'ల': 'l', 'వ': 'v', 'శ': 'sh', 'ష': 'sh', 'స': 's', 'హ': 'h',
    'ళ': 'l', 'క్ష': 'ksh',
    'ా': 'a', 'ి': 'i', 'ీ': 'ee', 'ు': 'u', 'ూ': 'oo', 'ృ': 'ru',
    'ె': 'e', 'ే': 'e', 'ై': 'ai', 'ొ': 'o', 'ో': 'o', 'ౌ': 'au', 'ం': 'm', '్': ''
}

TAMIL_MAP = {
    'அ': 'A', 'ஆ': 'Aa', 'இ': 'I', 'ஈ': 'Ee', 'உ': 'U', 'ஊ': 'Oo',
    'எ': 'E', 'ஏ': 'Ae', 'ஐ': 'Ai', 'ஒ': 'O', 'ஓ': 'O', 'ஔ': 'Au',
    'க': 'k', 'ங': 'ng', 'ச': 'ch', 'ஞ': 'ny', 'ட': 't', 'ண': 'n',
    'த': 't', 'ந': 'n', 'ப': 'p', 'ம': 'm', 'ய': 'y', 'ர': 'r',
    'ல': 'l', 'வ': 'v', 'ழ': 'zh', 'ள': 'l', 'ற': 'r', 'ன': 'n',
    'ஜ': 'j', 'ஷ': 'sh', 'ஸ': 's', 'ஹ': 'h', 'க்ஷ': 'ksh',
    'ா': 'a', 'ி': 'i', 'ீ': 'ee', 'ு': 'u', 'ூ': 'oo',
    'ெ': 'e', 'ே': 'ae', 'ை': 'ai', 'ொ': 'o', 'ோ': 'o', 'ௌ': 'au', '்': ''
}

# --- Common Vernacular Indian Names / Words Map ---
POPULAR_NAMES_MAP = {
    'राहुल': 'Rahul', 'शर्मा': 'Sharma', 'वर्मा': 'Varma', 'सिंह': 'Singh', 'कुमार': 'Kumar',
    'अमित': 'Amit', 'प्रिया': 'Priya', 'अंजलि': 'Anjali', 'सुरेश': 'Suresh', 'रमेश': 'Ramesh',
    'రాహుల్': 'Rahul', 'శర్మ': 'Sharma', 'వర్మ': 'Varma', 'కుమార్': 'Kumar', 'సురేష్': 'Suresh',
    'రమేష్': 'Ramesh', 'వెంకట్': 'Venkat', 'రెడ్డి': 'Reddy', 'రావు': 'Rao', 'లక్ష్మి': 'Lakshmi',
    'ராகுல்': 'Rahul', 'சர்மா': 'Sharma', 'சுரேஷ்': 'Suresh', 'ரமேஷ்': 'Ramesh', 'குமார்': 'Kumar',
    'முருகன்': 'Murugan', 'செல்வம்': 'Selvam', 'கார்த்திக்': 'Karthik', 'பிரியா': 'Priya'
}

# --- State Normalization Map ---
STATES_MAP = {
    'उत्तर प्रदेश': 'Uttar Pradesh', 'uttar pradesh': 'Uttar Pradesh', 'up': 'Uttar Pradesh', 'ఉత్తర ప్రదేశ్': 'Uttar Pradesh', 'உத்தரப் பிரதேசம்': 'Uttar Pradesh',
    'मध्य प्रदेश': 'Madhya Pradesh', 'madhya pradesh': 'Madhya Pradesh', 'mp': 'Madhya Pradesh', 'మధ్య ప్రదేశ్': 'Madhya Pradesh', 'மத்தியப் பிரதேசம்': 'Madhya Pradesh',
    'राजस्थान': 'Rajasthan', 'rajasthan': 'Rajasthan', 'రాజస్థాన్': 'Rajasthan', 'ராஜஸ்தான்': 'Rajasthan',
    'बिहार': 'Bihar', 'bihar': 'Bihar', 'బీహార్': 'Bihar', 'பீகார்': 'Bihar',
    'दिल्ली': 'Delhi', 'नई दिल्ली': 'New Delhi', 'delhi': 'Delhi', 'new delhi': 'New Delhi', 'ఢిల్లీ': 'Delhi', 'தில்லி': 'Delhi',
    'महाराष्ट्र': 'Maharashtra', 'maharashtra': 'Maharashtra', 'మహారాష్ట్ర': 'Maharashtra', 'மகாராஷ்டிரா': 'Maharashtra',
    'हरियाणा': 'Haryana', 'haryana': 'Haryana', 'హర్యానా': 'Haryana', 'ஹரியானா': 'Haryana',
    'पंजाब': 'Punjab', 'punjab': 'Punjab', 'పంజాబ్': 'Punjab', 'பஞ்சாப்': 'Punjab',
    'गुजरात': 'Gujarat', 'gujarat': 'Gujarat', 'గుజరాత్': 'Gujarat', 'குஜராத்': 'Gujarat',
    'आंध्र प्रदेश': 'Andhra Pradesh', 'andhra pradesh': 'Andhra Pradesh', 'andhra': 'Andhra Pradesh', 'ఆంధ్ర ప్రదేశ్': 'Andhra Pradesh', 'ఆంధ్ర': 'Andhra Pradesh', 'ஆந்திரப் பிரதேசம்': 'Andhra Pradesh',
    'तेलंगाना': 'Telangana', 'telangana': 'Telangana', 'తెలంగాణ': 'Telangana', 'தெலுங்கானா': 'Telangana',
    'तमिलनाडु': 'Tamil Nadu', 'tamil nadu': 'Tamil Nadu', 'tamilnadu': 'Tamil Nadu', 'తమిళనాడు': 'Tamil Nadu', 'தமிழ்நாடு': 'Tamil Nadu',
    'कर्नाटक': 'Karnataka', 'karnataka': 'Karnataka', 'కర్ణాటక': 'Karnataka', 'கர்நாடகா': 'Karnataka',
    'केरल': 'Kerala', 'kerala': 'Kerala', 'కేరళ': 'Kerala', 'கேரளா': 'Kerala',
    'पश्चिम बंगाल': 'West Bengal', 'west bengal': 'West Bengal', 'పశ్చిమ బెంగాల్': 'West Bengal', 'மேற்கு வங்காளம்': 'West Bengal',
    'ओडिशा': 'Odisha', 'odisha': 'Odisha', 'ఒడిశా': 'Odisha', 'ஒடிசா': 'Odisha',
    'झारखंड': 'Jharkhand', 'jharkhand': 'Jharkhand', 'జార్ఖండ్': 'Jharkhand',
    'छत्तीसगढ़': 'Chhattisgarh', 'chhattisgarh': 'Chhattisgarh', 'ఛత్తీస్‌గఢ్': 'Chhattisgarh',
    'उत्तराखंड': 'Uttarakhand', 'uttarakhand': 'Uttarakhand', 'ఉత్తరాఖండ్': 'Uttarakhand',
    'असम': 'Assam', 'assam': 'Assam', 'అస్సాం': 'Assam', 'அசாம்': 'Assam',
}

# --- Category Normalization Map ---
CATEGORY_MAP = {
    'सामान्य': 'General', 'जनरल': 'General', 'general': 'General', 'ur': 'General', 'unreserved': 'General', 'open': 'General', 'oc': 'General',
    'ఓపెన్': 'General', 'జనరల్': 'General', 'సాధారణ': 'General', 'பொதுப் பிரிவு': 'General', 'ஜெனரல்': 'General',
    'ओबीसी': 'OBC', 'अन्य पिछड़ा वर्ग': 'OBC', 'obc': 'OBC', 'bc': 'OBC',
    'ఓబీసీ': 'OBC', 'బీసీ': 'OBC', 'பிற்படுத்தப்பட்டோர்': 'OBC', 'ஓபிசி': 'OBC',
    'एससी': 'SC', 'अनुसूचित जाति': 'SC', 'sc': 'SC', 'scheduled caste': 'SC',
    'ఎస్సీ': 'SC', 'దళిత': 'SC', 'எஸ்.சி': 'SC', 'தாழ்த்தப்பட்டோர்': 'SC',
    'एसटी': 'ST', 'अनुसूचित जनजाति': 'ST', 'st': 'ST', 'scheduled tribe': 'ST',
    'ఎస్టీ': 'ST', 'గిరిజన': 'ST', 'எஸ்.டி': 'ST', 'பழங்குடியினர்': 'ST',
    'ईडब्ल्यूएस': 'EWS', 'ews': 'EWS', 'ఆర్థికంగా బలహీన': 'EWS', 'பொருளாதார ரீதியாக பின்தங்கிய': 'EWS'
}

# --- Gender Normalization Map ---
GENDER_MAP = {
    'पुरुष': 'Male', 'purush': 'Male', 'aadmi': 'Male', 'ladka': 'Male', 'male': 'Male', 'm': 'Male',
    'మగ': 'Male', 'పురుషుడు': 'Male', 'పురుష': 'Male', 'maga': 'Male', 'purushudu': 'Male',
    'ஆண்': 'Male', 'aan': 'Male',
    'महिला': 'Female', 'mahila': 'Female', 'aurat': 'Female', 'ladki': 'Female', 'female': 'Female', 'f': 'Female',
    'ఆడ': 'Female', 'స్త్రీ': 'Female', 'మహిళ': 'Female', 'aada': 'Female', 'sthree': 'Female',
    'பெண்': 'Female', 'pen': 'Female', 'magalir': 'Female',
    'अन्य': 'Other', 'transgender': 'Other', 'other': 'Other', 'ఇతరులు': 'Other', 'மற்றவை': 'Other', 'திருநங்கை': 'Other'
}

# --- Train Class Normalization Map ---
TRAIN_CLASS_MAP = {
    'स्लीपर': 'Sleeper (SL)', 'sleeper': 'Sleeper (SL)', 'sl': 'Sleeper (SL)',
    'స్లీపర్': 'Sleeper (SL)', 'ஸ்லீப்பர்': 'Sleeper (SL)',
    'थर्ड एसी': '3A (3 Tier AC)', '3ए': '3A (3 Tier AC)', '3a': '3A (3 Tier AC)', '3 ac': '3A (3 Tier AC)', 'third ac': '3A (3 Tier AC)',
    'తీర్డ్ ఏసీ': '3A (3 Tier AC)', '3ఏ': '3A (3 Tier AC)', 'த்ரீ ஏசி': '3A (3 Tier AC)',
    'सेकंड एसी': '2A (2 Tier AC)', '2ए': '2A (2 Tier AC)', '2a': '2A (2 Tier AC)', '2 ac': '2A (2 Tier AC)', 'second ac': '2A (2 Tier AC)',
    'సెకండ్ ఏసీ': '2A (2 Tier AC)', '2ఏ': '2A (2 Tier AC)', 'செகண்ட் ஏசி': '2A (2 Tier AC)',
    'फर्स्ट एसी': '1A (First AC)', '1ए': '1A (First AC)', '1a': '1A (First AC)', 'first ac': '1A (First AC)',
    'ఫస్ట్ ఏసీ': '1A (First AC)', '1ఏ': '1A (First AC)', 'பர்ஸ்ட் ஏசி': '1A (First AC)',
    'चेयर कार': 'Chair Car (CC)', 'सीसी': 'Chair Car (CC)', 'cc': 'Chair Car (CC)', 'chair car': 'Chair Car (CC)',
    'చైర్ కార్': 'Chair Car (CC)', 'சேர் கார்': 'Chair Car (CC)'
}

# --- Seat Preference Normalization Map ---
SEAT_PREF_MAP = {
    'खिड़की': 'Window Seat', 'विंडो': 'Window Seat', 'window': 'Window Seat', 'window seat': 'Window Seat',
    'విండో': 'Window Seat', 'కిటికీ': 'Window Seat', 'ஜன்னல்': 'Window Seat',
    'लोअर': 'Lower Berth', 'लोअर बर्थ': 'Lower Berth', 'नीचे वाली': 'Lower Berth', 'lower': 'Lower Berth', 'lower berth': 'Lower Berth',
    'లోయర్': 'Lower Berth', 'కింది బెర్త్': 'Lower Berth', 'லோயர் பெர்த்': 'Lower Berth',
    'अपर': 'Upper Berth', 'अपर बर्थ': 'Upper Berth', 'ऊपर वाली': 'Upper Berth', 'upper': 'Upper Berth', 'upper berth': 'Upper Berth',
    'అప్పర్': 'Upper Berth', 'அப்பர் பெர்த்': 'Upper Berth',
    'मिडिल': 'Middle Berth', 'बीच वाली': 'Middle Berth', 'middle': 'Middle Berth', 'middle berth': 'Middle Berth',
    'మిడిల్': 'Middle Berth', 'மிடில்': 'Middle Berth',
    'साइड लोअर': 'Side Lower', 'side lower': 'Side Lower', 'సైడ్ లోయర్': 'Side Lower', 'சைட் லோயர்': 'Side Lower'
}

# --- Occupation Normalization Map ---
OCCUPATION_MAP = {
    'किसान': 'Farmer / Agriculture', 'खेती': 'Farmer / Agriculture', 'farmer': 'Farmer / Agriculture', 'agriculture': 'Farmer / Agriculture',
    'రైతు': 'Farmer / Agriculture', 'వ్యవసాయం': 'Farmer / Agriculture', 'விவசாயி': 'Farmer / Agriculture',
    'व्यापारी': 'Business / Self-Employed', 'दुकान': 'Business / Self-Employed', 'business': 'Business / Self-Employed', 'shop': 'Business / Self-Employed',
    'వ్యాపారం': 'Business / Self-Employed', 'வியாபாரி': 'Business / Self-Employed',
    'नौकरी': 'Salaried / Private Employee', 'सर्विस': 'Salaried / Private Employee', 'job': 'Salaried / Private Employee', 'private job': 'Salaried / Private Employee',
    'ఉద్యోగం': 'Salaried / Private Employee', 'வேலை': 'Salaried / Private Employee',
    'सरकारी नौकरी': 'Government Employee', 'govt job': 'Government Employee', 'government job': 'Government Employee',
    'ప్రభుత్వ ఉద్యోగం': 'Government Employee', 'அரசு வேலை': 'Government Employee',
    'मजदूर': 'Daily Wage Worker', 'labour': 'Daily Wage Worker', 'daily wage': 'Daily Wage Worker',
    'కూలీ': 'Daily Wage Worker', 'கூலித் தொழிலாளி': 'Daily Wage Worker'
}

def transliterate_indic_to_english(text: str) -> str:
    """Converts native Indic text (Hindi, Telugu, Tamil) to readable Roman/English letters."""
    if not text:
        return ""

    words = text.split()
    translated_words = []

    for word in words:
        # Check known dictionary first
        if word in POPULAR_NAMES_MAP:
            translated_words.append(POPULAR_NAMES_MAP[word])
            continue

        res = []
        i = 0
        while i < len(word):
            # Check 2-character conjuncts first
            two_chars = word[i:i+2]
            char = word[i]

            if two_chars in DEVANAGARI_MAP:
                res.append(DEVANAGARI_MAP[two_chars])
                i += 2
            elif two_chars in TELUGU_MAP:
                res.append(TELUGU_MAP[two_chars])
                i += 2
            elif two_chars in TAMIL_MAP:
                res.append(TAMIL_MAP[two_chars])
                i += 2
            elif char in DEVANAGARI_MAP:
                res.append(DEVANAGARI_MAP[char])
                i += 1
            elif char in TELUGU_MAP:
                res.append(TELUGU_MAP[char])
                i += 1
            elif char in TAMIL_MAP:
                res.append(TAMIL_MAP[char])
                i += 1
            else:
                res.append(char)
                i += 1

        t_word = "".join(res).strip()
        if t_word:
            translated_words.append(t_word.capitalize())

    return " ".join(translated_words)

def normalize_field_to_english(field_name: str, raw_value: Any) -> Any:
    """Converts a specific form field value into standardized English."""
    if raw_value is None:
        return ""

    val_str = str(raw_value).strip()
    if not val_str:
        return ""

    val_lower = val_str.lower().strip()
    clean_field = field_name.lower().strip()

    # 1. Gender
    if clean_field in ["gender", "ling"]:
        for k, v in GENDER_MAP.items():
            if k in val_lower or val_lower == k.lower():
                return v
        return val_str.title()

    # 2. Category
    if clean_field in ["category", "caste_category"]:
        for k, v in CATEGORY_MAP.items():
            if k in val_lower or val_lower == k.lower():
                return v
        return val_str.upper()

    # 3. State
    if clean_field in ["state", "domicile", "home_state"]:
        for k, v in STATES_MAP.items():
            if k in val_lower or val_lower == k.lower():
                return v
        return val_str.title()

    # 4. Class Type (Train)
    if clean_field in ["class_type", "travel_class", "class"]:
        for k, v in TRAIN_CLASS_MAP.items():
            if k in val_lower or val_lower == k.lower():
                return v
        return val_str.title()

    # 5. Seat Preference
    if clean_field in ["seat_preference", "seat_pref", "seat"]:
        for k, v in SEAT_PREF_MAP.items():
            if k in val_lower or val_lower == k.lower():
                return v
        return val_str.title()

    # 6. Occupation
    if clean_field in ["occupation", "pesha"]:
        for k, v in OCCUPATION_MAP.items():
            if k in val_lower or val_lower == k.lower():
                return v
        return val_str.title()

    # 7. Route / Station
    if clean_field in ["route", "from_to", "source_destination"]:
        # Standardize separators like "se", "nundi", "to", "->", "mudhal"
        cleaned_route = re.sub(r"\s*(?:se|nundi|mudhal|to|->|→|-)\s*", " to ", val_str, flags=re.IGNORECASE)
        parts = [p.strip() for p in cleaned_route.split(" to ") if p.strip()]
        norm_parts = []
        for p in parts:
            norm_p = p
            for k, v in STATES_MAP.items():
                if k in p.lower():
                    norm_p = v
                    break
            # If native script remains, transliterate
            if re.search(r"[\u0B80-\u0BFF\u0C00-\u0C7F\u0900-\u097F]", norm_p):
                norm_p = transliterate_indic_to_english(norm_p)
            norm_parts.append(norm_p.title())
        return " to ".join(norm_parts) if norm_parts else val_str.title()

    # 8. Names & Free Text (Full Name, Father's Name, Sub-Caste, District)
    if clean_field in ["full_name", "name", "father_name", "sub_caste", "district"]:
        # If native script detected, transliterate to English
        if re.search(r"[\u0B80-\u0BFF\u0C00-\u0C7F\u0900-\u097F]", val_str):
            return transliterate_indic_to_english(val_str)
        return val_str.title()

    return val_str

def normalize_application_to_english(app_data: Dict[str, Any]) -> Dict[str, Any]:
    """Takes a dictionary of collected form data and converts all values to clean English for DB storage."""
    english_data = dict(app_data)

    field_mappings = [
        "full_name",
        "gender",
        "category",
        "state",
        "father_name",
        "occupation",
        "district",
        "sub_caste",
        "class_type",
        "seat_preference",
        "route",
        "source",
        "destination"
    ]

    for field in field_mappings:
        if field in english_data and english_data[field]:
            english_data[field] = normalize_field_to_english(field, english_data[field])

    return english_data

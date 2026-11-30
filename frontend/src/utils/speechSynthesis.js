// Web Speech API - Multilingual Text to Speech helper for TrueSeva

let cachedVoices = [];

if (typeof window !== 'undefined' && window.speechSynthesis) {
  cachedVoices = window.speechSynthesis.getVoices() || [];
  window.speechSynthesis.onvoiceschanged = () => {
    try {
      cachedVoices = window.speechSynthesis.getVoices() || [];
    } catch (e) {}
  };
}

export function getPreferredVoice(langCode = 'en') {
  if (typeof window === 'undefined' || !window.speechSynthesis) return null;

  const voices = window.speechSynthesis.getVoices();
  if (voices && voices.length > 0) {
    cachedVoices = voices;
  }

  const langMap = {
    'hi': ['hi-IN', 'hi'],
    'hinglish': ['hi-IN', 'en-IN', 'hi'],
    'ta': ['ta-IN', 'ta'],
    'te': ['te-IN', 'te'],
    'en': ['en-IN', 'en-GB', 'en-US', 'en'],
  };

  const targetPrefixes = langMap[langCode] || ['en-IN', 'hi-IN'];

  // Try exact or prefix matches
  for (const prefix of targetPrefixes) {
    const voice = cachedVoices.find(v => v.lang && v.lang.toLowerCase().startsWith(prefix.toLowerCase()));
    if (voice) return voice;
  }

  // Fallback to Indian English or first voice
  return cachedVoices.find(v => v.lang && v.lang.includes('IN')) || cachedVoices[0] || null;
}

export function speakText(text, optionsOrLang = {}) {
  let options = {};
  if (typeof optionsOrLang === 'string') {
    options = { lang: optionsOrLang };
  } else if (typeof optionsOrLang === 'object') {
    options = optionsOrLang || {};
  }
  const { lang = 'en', onStart, onEnd, onError } = options;

  if (typeof window === 'undefined' || !window.speechSynthesis) {
    console.warn('SpeechSynthesis is not supported in this browser.');
    if (onEnd) onEnd();
    return;
  }

  window.speechSynthesis.cancel();

  // Clean special characters so TTS doesn't read punctuation aloud
  const cleanSpeech = text
    .replace(/[•*#_~`]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();

  const utterance = new SpeechSynthesisUtterance(cleanSpeech);
  // Relaxed 0.88 pace for clear and comfortable citizen listening in vernacular languages
  utterance.rate = 0.88;
  utterance.pitch = 1.0;

  const bcpMap = {
    'hi': 'hi-IN',
    'hinglish': 'hi-IN',
    'ta': 'ta-IN',
    'te': 'te-IN',
    'en': 'en-IN',
  };
  utterance.lang = bcpMap[lang] || 'en-IN';

  const voice = getPreferredVoice(lang);
  if (voice) {
    utterance.voice = voice;
  }

  utterance.onstart = () => {
    if (onStart) onStart();
  };

  utterance.onend = () => {
    if (onEnd) onEnd();
  };

  utterance.onerror = (event) => {
    console.warn('SpeechSynthesis error:', event);
    if (onError) onError(event);
    if (onEnd) onEnd();
  };

  window.speechSynthesis.speak(utterance);
}

export function stopSpeaking() {
  if (typeof window !== 'undefined' && window.speechSynthesis) {
    window.speechSynthesis.cancel();
  }
}

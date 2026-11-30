import React, { useState, useEffect, useRef } from 'react';
import MicButton from '../components/MicButton';
import LiveTranscript from '../components/LiveTranscript';
import ApplicationSummary from '../components/ApplicationSummary';
import SubmissionSuccessCard from '../components/SubmissionSuccessCard';
import { speakText, stopSpeaking } from '../utils/speechSynthesis';
import {
  playMicStartSound,
  playSuccessChime,
  playCelebrationChime
} from '../utils/audioFeedback';
import { sendChatMessage } from '../services/api';
import {
  Sparkles,
  AlertCircle,
  Volume2,
  RefreshCw,
  HelpCircle,
  Loader2,
  FileText,
  PauseCircle,
  ChevronDown,
  ChevronUp,
  Globe
} from 'lucide-react';

const LANGUAGES = [
  { code: 'hi', label: 'हिंदी', fullName: 'Hindi' },
  { code: 'en', label: 'English', fullName: 'English' },
  { code: 'hinglish', label: 'Hinglish', fullName: 'Hinglish' },
  { code: 'ta', label: 'தமிழ்', fullName: 'Tamil' },
  { code: 'te', label: 'తెలుగు', fullName: 'Telugu' },
];

const BCP_MAP = {
  hi: 'hi-IN',
  en: 'en-IN',
  hinglish: 'hi-IN',
  ta: 'ta-IN',
  te: 'te-IN',
};

export default function HomeScreen({ onViewHistory }) {
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [showDemoGuide, setShowDemoGuide] = useState(false);

  const [transcript, setTranscript] = useState('');
  const [interimTranscript, setInterimTranscript] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const [isSpeechSupported, setIsSpeechSupported] = useState(true);

  // Conversational state
  const [currentState, setCurrentState] = useState('INIT');
  const [pendingValue, setPendingValue] = useState(null);
  const [collectedData, setCollectedData] = useState({});
  const [applicationNumber, setApplicationNumber] = useState(null);
  const [formType, setFormType] = useState(null);
  const [currentLanguage, setCurrentLanguage] = useState('hi');
  const [activeQuestion, setActiveQuestion] = useState({
    hindi: '“Boliye… kya kaam hai aapka?”',
    english: 'Speak... what can I help you with today? (Hindi, English, Hinglish, Tamil, Telugu)',
    speechText: 'बोलिए, क्या काम है आपका? आप कह सकते हैं: नीट फॉर्म भरना है, या आय प्रमाण पत्र बनाना है।'
  });
  const [lastIntent, setLastIntent] = useState('');

  const recognitionRef = useRef(null);

  // Initialize SpeechRecognition with currentLanguage
  useEffect(() => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      setIsSpeechSupported(false);
      setErrorMessage(
        'इस ब्राउज़र में Speech Recognition सपोर्ट नहीं है। कृपया Google Chrome इस्तेमाल करें।'
      );
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = BCP_MAP[currentLanguage] || 'hi-IN';

    recognition.onstart = () => {
      stopSpeaking();
      setIsSpeaking(false);
      setIsListening(true);
      setIsPaused(false);
      setErrorMessage('');
      setInterimTranscript('');
      playMicStartSound();
    };

    recognition.onresult = (event) => {
      let currentInterim = '';
      let finalTranscriptChunk = '';

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const item = event.results[i];
        if (item.isFinal) {
          finalTranscriptChunk += item[0].transcript;
        } else {
          currentInterim += item[0].transcript;
        }
      }

      if (finalTranscriptChunk) {
        setTranscript((prev) =>
          prev ? `${prev} ${finalTranscriptChunk}` : finalTranscriptChunk
        );
      }
      setInterimTranscript(currentInterim);
    };

    recognition.onerror = (event) => {
      console.warn('Speech recognition error:', event.error);
      setIsListening(false);
      if (event.error === 'not-allowed') {
        setErrorMessage(
          'माइक्रोफ़ोन की अनुमति नहीं मिली। कृपया ब्राउज़र सेटिंग्स में माइक्रोफ़ोन चालू करें।'
        );
      } else if (event.error === 'no-speech') {
        setErrorMessage('कोई आवाज़ नहीं सुनाई दी। कृपया दोबारा माइक दबाकर बोलें।');
      } else if (event.error !== 'aborted') {
        setErrorMessage(`आवाज़ पहचानने में समस्या आई (${event.error})`);
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      setInterimTranscript('');
    };

    recognitionRef.current = recognition;

    if (typeof window !== 'undefined' && window.speechSynthesis) {
      window.speechSynthesis.onvoiceschanged = () => {
        window.speechSynthesis.getVoices();
      };
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.abort();
      }
      stopSpeaking();
    };
  }, [currentLanguage]);

  useEffect(() => {
    if (!isListening && transcript && transcript.trim().length > 0) {
      handleProcessVoiceInput(transcript.trim());
    }
  }, [isListening, transcript]);

  const handleProcessVoiceInput = async (spokenText) => {
    setIsLoading(true);
    setErrorMessage('');

    try {
      const response = await sendChatMessage({
        transcript: spokenText,
        currentState,
        collectedData,
        pendingValue,
        formType,
        language: currentLanguage,
      });

      setIsLoading(false);
      setLastIntent(response.recognized_intent);
      setCurrentState(response.next_state);
      setPendingValue(response.pending_value || null);

      if (response.language) {
        setCurrentLanguage(response.language);
      }

      if (response.form_type) {
        setFormType(response.form_type);
      }

      if (response.status === 'paused') {
        setIsPaused(true);
      } else {
        setIsPaused(false);
      }

      if (response.collected_data) {
        setCollectedData(response.collected_data);
      }

      if (response.application_number) {
        setApplicationNumber(response.application_number);
        playCelebrationChime();
      } else if (response.next_state.includes('COLLECTING_') && response.status === 'success') {
        playSuccessChime();
      }

      const nextQ = {
        hindi: response.question_hindi,
        english: response.question_english,
        speechText: response.speech_text,
      };
      setActiveQuestion(nextQ);

      speakResponse(nextQ.speechText, response.language || currentLanguage);
    } catch (err) {
      setIsLoading(false);
      console.error('Failed to process message:', err);
      setErrorMessage('सर्वर से जुड़ने में समस्या आई। कृपया फिर प्रयास करें।');
    }
  };

  const handleLanguageSwitchButton = (langCode) => {
    setCurrentLanguage(langCode);
    // If user is already in a conversation, trigger language switch immediately
    if (currentState !== 'INIT') {
      const switchVoiceCommands = {
        hi: 'hindi mein baat karo',
        en: 'english please',
        hinglish: 'hinglish mein bolo',
        ta: 'tamil la pesunga',
        te: 'telugu lo matladandi',
      };
      handleProcessVoiceInput(switchVoiceCommands[langCode] || langCode);
    }
  };

  const speakResponse = (textToSpeak, langCode) => {
    stopSpeaking();
    setIsSpeaking(true);
    speakText(textToSpeak, {
      lang: langCode || currentLanguage,
      onStart: () => setIsSpeaking(true),
      onEnd: () => setIsSpeaking(false),
      onError: () => setIsSpeaking(false),
    });
  };

  const handleToggleListening = () => {
    if (!recognitionRef.current) return;

    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      stopSpeaking();
      setIsSpeaking(false);
      setErrorMessage('');
      setTranscript('');
      setInterimTranscript('');
      setIsPaused(false);
      try {
        recognitionRef.current.start();
      } catch (err) {
        console.error('Error starting recognition:', err);
        recognitionRef.current.stop();
        setTimeout(() => {
          try {
            recognitionRef.current.start();
          } catch (e) {
            console.error('Restart failed:', e);
          }
        }, 150);
      }
    }
  };

  const handleReplayVoice = () => {
    if (activeQuestion.speechText) {
      speakResponse(activeQuestion.speechText, currentLanguage);
    }
  };

  const handleQuickReply = (text) => {
    setTranscript(text);
    handleProcessVoiceInput(text);
  };

  const handleResetSession = () => {
    stopSpeaking();
    setIsSpeaking(false);
    setIsListening(false);
    setIsPaused(false);
    setTranscript('');
    setInterimTranscript('');
    setErrorMessage('');
    setCurrentState('INIT');
    setPendingValue(null);
    setLastIntent('');
    setFormType(null);
    setCurrentLanguage('hi');
    setCollectedData({});
    setApplicationNumber(null);
    setActiveQuestion({
      hindi: '“Boliye… kya kaam hai aapka?”',
      english: 'Speak... what can I help you with today? (Hindi, English, Hinglish, Tamil, Telugu)',
      speechText: 'बोलिए, क्या काम है आपका? आप कह सकते हैं: नीट फॉर्म भरना है, या आय प्रमाण पत्र बनाना है।'
    });
  };

  const isCompleted = currentState === 'SUBMITTED';

  return (
    <div className="mobile-shell">
      {/* Top Header */}
      <header className="app-header">
        <div className="header-top-bar">
          <div className="badge-govt">
            <span className="flag-icon">🇮🇳</span>
            <span className="badge-text">TrueSeva • सेवा आपके बोल पर</span>
          </div>

          <button
            type="button"
            className="demo-toggle-btn"
            onClick={() => setShowDemoGuide(!showDemoGuide)}
            title="Guide"
          >
            <FileText size={13} />
            <span>Guide</span>
            {showDemoGuide ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
          </button>
        </div>

        <h1 className="brand-title">TrueSeva</h1>
        <p className="brand-subtitle">
          साइबर कैफ़े जाने की ज़रूरत नहीं, बस अपनी भाषा में बोलें
        </p>

        {/* Language Selection Buttons Bar */}
        <div className="lang-selector-bar">
          <div className="lang-selector-label">
            <Globe size={13} />
            <span>भाषा चुनें (Language):</span>
          </div>
          <div className="lang-buttons-row">
            {LANGUAGES.map((lang) => (
              <button
                key={lang.code}
                type="button"
                className={`lang-btn ${currentLanguage === lang.code ? 'active' : ''}`}
                onClick={() => handleLanguageSwitchButton(lang.code)}
                title={lang.fullName}
              >
                {lang.label}
              </button>
            ))}
          </div>
        </div>
      </header>

      {/* Demo Guide Drawer */}
      {showDemoGuide && (
        <div className="demo-guide-card">
          <h4 className="guide-title">🌐 Language Voice Switching</h4>
          <p style={{ margin: '0 0 6px 0', fontSize: '11.5px', color: '#475569' }}>
            Switch language anytime by voice or buttons:
          </p>
          <ul style={{ paddingLeft: '18px', lineHeight: '1.6', fontSize: '11.5px', color: '#334155' }}>
            <li><strong>English:</strong> “English please” / “Speak in English”</li>
            <li><strong>Hindi:</strong> “Hindi mein baat karo” / “हिंदी में बोलो”</li>
            <li><strong>Tamil:</strong> “Tamil la pesunga” / “தமிழில் பேசுங்கள்”</li>
            <li><strong>Telugu:</strong> “Telugu lo matladandi” / “తెలుగులో మాట్లాడండి”</li>
          </ul>
        </div>
      )}

      {/* Main Conversational Content */}
      <main className="main-content">
        {isCompleted ? (
          <SubmissionSuccessCard
            applicationNumber={applicationNumber}
            collectedData={collectedData}
            onReset={handleResetSession}
            onViewHistory={onViewHistory}
          />
        ) : (
          <>
            {/* Assistant Question Card */}
            <div className={`prompt-hero-card ${isSpeaking ? 'speaking-active' : ''} ${isPaused ? 'paused-active' : ''}`}>
              <div className="card-top-row">
                <div className="prompt-badge">
                  <Sparkles size={15} className="text-amber-500" />
                  <span>
                    {formType === 'INCOME_CERTIFICATE'
                      ? 'आय प्रमाण पत्र (Income Certificate)'
                      : formType === 'NEET_2026'
                      ? 'NEET 2026 Voice Form'
                      : 'Voice Assistant • बोलिए'}
                  </span>
                </div>

                {isSpeaking ? (
                  <div className="speaking-pill" onClick={stopSpeaking}>
                    <span className="speaker-wave-bar bar-1"></span>
                    <span className="speaker-wave-bar bar-2"></span>
                    <span className="speaker-wave-bar bar-3"></span>
                    <span>बोल रहे हैं...</span>
                  </div>
                ) : (
                  <button
                    type="button"
                    className="audio-replay-btn"
                    onClick={handleReplayVoice}
                    title="फिर से सुनें (Listen again)"
                  >
                    <Volume2 size={15} />
                    <span>फिर से सुनें</span>
                  </button>
                )}
              </div>

              <h2 className="voice-prompt-text">{activeQuestion.hindi}</h2>
              {activeQuestion.english && (
                <div className="voice-prompt-sub-box">
                  <span className="sub-lang-pill">ENG / अर्थ</span>
                  <p className="voice-prompt-sub">{activeQuestion.english}</p>
                </div>
              )}

              {isPaused && (
                <div className="pause-badge">
                  <PauseCircle size={14} />
                  <span>प्रक्रिया रुकी हुई है • जब तैयार हों माइक दबाएं</span>
                </div>
              )}

              {currentState.includes('CONFIRM') && !isPaused && (
                <div className="confirming-badge">
                  <span>👉 पुष्टि करें: “हाँ” बोलें या सही जानकारी बताएं</span>
                </div>
              )}

              {/* Quick Action Chips */}
              <div className="quick-actions-row">
                {currentState.includes('CONFIRM') && (
                  <>
                    <button
                      type="button"
                      className="quick-chip affirmative"
                      onClick={() => handleQuickReply('Haan sahi hai')}
                    >
                      ✓ हाँ / Yes / ஆம் / అవును
                    </button>
                    <button
                      type="button"
                      className="quick-chip negative"
                      onClick={() => handleQuickReply('Nahi galat hai')}
                    >
                      ✗ नहीं / No / இல்லை / కాదు
                    </button>
                  </>
                )}
                {currentState.includes('REVIEW_SUMMARY') && (
                  <button
                    type="button"
                    className="quick-chip submit-accent"
                    onClick={() => handleQuickReply('Haan submit karo')}
                  >
                    🚀 हाँ, सबमिट करें / Submit
                  </button>
                )}
                {currentState !== 'INIT' && !isPaused && (
                  <>
                    <button
                      type="button"
                      className="quick-chip neutral"
                      onClick={() => handleQuickReply('Peechhe jao')}
                      title="पिछला सवाल (Go Back)"
                    >
                      ↩️ पीछे जाएं (Go Back)
                    </button>
                    <button
                      type="button"
                      className="quick-chip neutral"
                      onClick={() => handleQuickReply('Ruko')}
                    >
                      ⏸️ रुको (Pause)
                    </button>
                    <button
                      type="button"
                      className="quick-chip cancel-chip"
                      onClick={() => handleQuickReply('Cancel karo')}
                      title="आवेदन रद्द करें (Cancel)"
                    >
                      ❌ कैंसिल
                    </button>
                  </>
                )}
              </div>
            </div>

            {/* Error notifications */}
            {!isSpeechSupported && (
              <div className="alert-card warning">
                <AlertCircle size={20} />
                <div>
                  <strong>Web Speech API Not Available</strong>
                  <p>{errorMessage}</p>
                </div>
              </div>
            )}

            {errorMessage && isSpeechSupported && (
              <div className="alert-card error">
                <AlertCircle size={20} />
                <div>{errorMessage}</div>
              </div>
            )}

            {/* Processing Indicator */}
            {isLoading && (
              <div className="loading-card">
                <Loader2 className="spinner" size={20} />
                <span>प्रोसेस कर रहे हैं... (Processing...)</span>
              </div>
            )}

            {/* Large Centered Microphone Button */}
            <div className="mic-section">
              <MicButton
                isListening={isListening}
                onClick={handleToggleListening}
                disabled={!isSpeechSupported || isLoading}
                error={Boolean(errorMessage)}
              />
            </div>

            {/* Live Spoken Transcript */}
            <LiveTranscript
              transcript={transcript}
              interimTranscript={interimTranscript}
              isListening={isListening}
              currentLanguage={currentLanguage}
            />

            {/* Real-time Application Summary */}
            <ApplicationSummary
              collectedData={collectedData}
              currentState={currentState}
              pendingValue={pendingValue}
              formType={formType}
            />

            {/* Reset / Start Over Action */}
            {(currentState !== 'INIT' || transcript) && (
              <button
                type="button"
                className="clear-button"
                onClick={handleResetSession}
              >
                <RefreshCw size={14} />
                <span>शुरू से शुरू करें (Start Over)</span>
              </button>
            )}
          </>
        )}
      </main>

      {/* Footer Info */}
      <footer className="app-footer">
        <div className="footer-pill">
          <HelpCircle size={13} />
          <span>India DPI • Hindi • English • Hinglish • Tamil • Telugu</span>
        </div>
      </footer>
    </div>
  );
}

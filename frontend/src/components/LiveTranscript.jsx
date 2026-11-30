import React from 'react';
import { Volume2, MessageSquare } from 'lucide-react';

export default function LiveTranscript({ transcript, interimTranscript, isListening, currentLanguage = 'hi' }) {
  const displayText = transcript || interimTranscript;

  const langBadgeMap = {
    hi: '🇮🇳 हिन्दी',
    hinglish: '🇮🇳 Hinglish',
    ta: '🇮🇳 தமிழ்',
    te: '🇮🇳 తెలుగు',
    en: '🇬🇧 English',
  };

  const placeholderMap = {
    hi: isListening ? 'अब बोलिए, हम सुन रहे हैं...' : 'माइक दबाएं और कहें: “NEET form bharna hai” या “आय प्रमाण पत्र”',
    hinglish: isListening ? 'Ab bolein, sun rahe hain...' : 'Mic dabayein aur kahein: “NEET form bharna hai” ya “Income certificate”',
    ta: isListening ? 'இப்போது பேசுங்கள், கேட்கிறோம்...' : 'மைக் அழுத்தி கூறவும்: “NEET விண்ணப்பம்” அல்லது “வருமான சான்றிதழ்”',
    te: isListening ? 'ఇప్పుడు మాట్లాడండి, వింటున్నాం...' : 'మైక్ నొక్కి చెప్పండి: “NEET దరఖాస్తు” లేదా “ఆదాయ ధృవీకరణ”',
    en: isListening ? 'Listening now... please speak...' : 'Tap mic and say: “Apply for NEET” or “Income Certificate”',
  };

  const chipsMap = {
    hi: ['“नीट फॉर्म भरना है”', '“आय प्रमाण पत्र”', '“जाति प्रमाण पत्र”'],
    hinglish: ['“NEET form bharna hai”', '“Income certificate”', '“Caste certificate”'],
    ta: ['“NEET விண்ணப்பம்”', '“வருமான சான்றிதழ்”', '“சாதி சான்றிதழ்”'],
    te: ['“NEET దరఖాస్తు”', '“ఆదాయ ధృవీకరణ”', '“కుల ధృవీకరణ”'],
    en: ['“Apply for NEET”', '“Income Certificate”', '“Caste Certificate”'],
  };

  const activeChips = chipsMap[currentLanguage] || chipsMap.hi;

  return (
    <div className="transcript-card">
      <div className="transcript-header">
        <div className="transcript-title">
          <MessageSquare size={16} className="text-blue-500" />
          <span>आपकी आवाज़ (Live Voice Transcript)</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span className="lang-tag-pill">{langBadgeMap[currentLanguage] || 'हिन्दी'}</span>
          {isListening && (
            <span className="live-pill">
              <span className="live-indicator-pulse"></span>
              Live
            </span>
          )}
        </div>
      </div>

      <div className="transcript-body">
        {displayText ? (
          <p className="transcript-text">
            <span>{transcript}</span>
            {interimTranscript && (
              <span className="transcript-interim"> {interimTranscript}</span>
            )}
          </p>
        ) : (
          <p className="transcript-placeholder">
            {placeholderMap[currentLanguage] || placeholderMap.hi}
          </p>
        )}
      </div>

      <div className="example-chips">
        <span className="chip-label">उदा. (Example):</span>
        {activeChips.map((chip, idx) => (
          <span key={idx} className="example-chip">{chip}</span>
        ))}
      </div>
    </div>
  );
}

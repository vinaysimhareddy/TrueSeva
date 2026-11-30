import React, { useState } from 'react';
import { Languages, Check, Sparkles, ArrowRight } from 'lucide-react';
import { getTranslation } from '../i18n/translations';

export const LANGUAGE_OPTIONS = [
  {
    code: 'en',
    label: 'English',
    nativeLabel: 'English',
    desc: 'Default interface in clear English',
    greeting: 'Welcome to TrueSeva'
  },
  {
    code: 'hi',
    label: 'Hindi',
    nativeLabel: 'हिन्दी',
    desc: 'सरल और स्पष्ट हिंदी इंटरफेस',
    greeting: 'ट्रूसेवा में आपका स्वागत है'
  },
  {
    code: 'te',
    label: 'Telugu',
    nativeLabel: 'తెలుగు',
    desc: 'సులభమైన తెలుగు ఇంటర్‌ఫేస్',
    greeting: 'ట్రూసేవ కు స్వాగతం'
  },
  {
    code: 'ta',
    label: 'Tamil',
    nativeLabel: 'தமிழ்',
    desc: 'எளிய தமிழ் இடைமுகம்',
    greeting: 'ட்ரூசேவாவுக்கு நல்வரவு'
  },
  {
    code: 'hinglish',
    label: 'Hinglish',
    nativeLabel: 'Hinglish',
    desc: 'Everyday spoken mix of Hindi & English',
    greeting: 'TrueSeva me aapka swagat hai'
  }
];

export default function LanguageSelectionModal({
  isOpen,
  initialLanguage = 'en',
  onConfirmLanguage
}) {
  const [selectedLang, setSelectedLang] = useState(initialLanguage || 'en');

  if (!isOpen) return null;

  const handleConfirm = () => {
    // Default to 'en' if nothing selected
    const finalLang = selectedLang || 'en';
    onConfirmLanguage(finalLang);
  };

  return (
    <div className="lang-modal-overlay">
      <div className="lang-modal-backdrop" />

      <div className="lang-modal-card" role="dialog" aria-modal="true">
        {/* Modal Header */}
        <div className="lang-modal-header">
          <div className="lang-modal-icon-badge">
            <Languages size={26} />
          </div>
          <div className="lang-modal-title-box">
            <div className="lang-modal-tag">
              <Sparkles size={13} />
              <span>{getTranslation('personalizeExp', selectedLang)}</span>
            </div>
            <h2 className="lang-modal-title">{getTranslation('selectAppLanguage', selectedLang)}</h2>
            <p className="lang-modal-subtitle">
              {getTranslation('choosePrefLang', selectedLang)}
              <span className="lang-modal-note"> {getTranslation('changeAnytime', selectedLang)}</span>
            </p>
          </div>
        </div>

        {/* Language Selection Grid */}
        <div className="lang-modal-grid">
          {LANGUAGE_OPTIONS.map((lang) => {
            const isSelected = selectedLang === lang.code;
            return (
              <button
                key={lang.code}
                type="button"
                className={`lang-option-tile ${isSelected ? 'selected' : ''}`}
                onClick={() => setSelectedLang(lang.code)}
              >
                <div className="lang-tile-left">
                  <div className={`lang-tile-radio ${isSelected ? 'checked' : ''}`}>
                    {isSelected && <Check size={14} />}
                  </div>
                  <div className="lang-tile-text">
                    <div className="lang-tile-native">{lang.nativeLabel}</div>
                    <div className="lang-tile-name">{lang.label}</div>
                    <div className="lang-tile-desc">{lang.desc}</div>
                  </div>
                </div>
                <div className="lang-tile-greeting">
                  “{lang.greeting}”
                </div>
              </button>
            );
          })}
        </div>

        {/* Modal Footer */}
        <div className="lang-modal-footer">
          <p className="lang-modal-footer-hint">
            {getTranslation('voiceHint', selectedLang)}
          </p>

          <button
            type="button"
            className="btn-confirm-lang"
            onClick={handleConfirm}
          >
            <span>{getTranslation('continueWith', selectedLang)} {LANGUAGE_OPTIONS.find(l => l.code === selectedLang)?.nativeLabel || 'English'}</span>
            <ArrowRight size={18} />
          </button>
        </div>
      </div>
    </div>
  );
}

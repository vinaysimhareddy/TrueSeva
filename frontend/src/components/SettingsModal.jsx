import React from 'react';
import { Show, SignInButton, useUser, UserButton } from '@clerk/react';
import {
  Settings,
  X,
  Languages,
  Check,
  User,
  Volume2,
  VolumeX,
  Sparkles,
  CheckCircle2
} from 'lucide-react';
import { LANGUAGE_OPTIONS } from './LanguageSelectionModal';
import { getTranslation } from '../i18n/translations';

export default function SettingsModal({
  isOpen,
  onClose,
  currentLanguage = 'en',
  onSelectLanguage,
  voiceEnabled,
  onToggleVoice
}) {
  const { isSignedIn, user } = useUser();

  if (!isOpen) return null;

  const t = (key) => getTranslation(key, currentLanguage);

  return (
    <div className="settings-modal-overlay">
      <div className="settings-modal-backdrop" onClick={onClose} />

      <div className="settings-modal-card" role="dialog" aria-modal="true">
        {/* Header */}
        <div className="settings-modal-header">
          <div className="settings-modal-header-left">
            <div className="settings-header-icon-box">
              <Settings size={22} />
            </div>
            <div>
              <h2 className="settings-modal-title">{t('settingsTitle')}</h2>
              <p className="settings-modal-subtitle">{t('choosePrefLang')}</p>
            </div>
          </div>
          <button
            type="button"
            className="btn-modal-close"
            onClick={onClose}
            title={t('close')}
          >
            <X size={20} />
          </button>
        </div>

        {/* Content Body */}
        <div className="settings-modal-body">
          {/* 1. User Profile Section */}
          <div className="settings-group-card">
            <div className="settings-group-title">
              <User size={18} />
              <span>{t('profileSection')}</span>
            </div>

            <Show when="signed-in">
              <div className="settings-profile-row">
                <div className="settings-profile-avatar">
                  {user?.imageUrl ? (
                    <img src={user.imageUrl} alt={user.fullName || 'User'} />
                  ) : (
                    <User size={24} />
                  )}
                </div>
                <div className="settings-profile-info">
                  <div className="settings-profile-name">
                    {user?.fullName || user?.firstName || 'TrueSeva User'}
                  </div>
                  <div className="settings-profile-email">
                    {user?.primaryEmailAddress?.emailAddress || user?.username || ''}
                  </div>
                </div>
                <div style={{ marginLeft: 'auto' }}>
                  <UserButton />
                </div>
              </div>
            </Show>

            <Show when="signed-out">
              <div className="settings-guest-row">
                <div className="settings-guest-info">
                  <span className="settings-guest-label">{t('guestUser')}</span>
                  <span className="settings-guest-hint">Sign in to save your task history permanently across devices.</span>
                </div>
                <SignInButton mode="modal">
                  <button type="button" className="btn-settings-signin">
                    {t('signIn')}
                  </button>
                </SignInButton>
              </div>
            </Show>
          </div>

          {/* 2. UI Language Section (Core Step 3 Requirement) */}
          <div className="settings-group-card">
            <div className="settings-group-title">
              <Languages size={18} />
              <span>{t('languageSection')}</span>
            </div>
            <p className="settings-group-desc">
              {t('choosePrefLang')}
            </p>

            <div className="settings-lang-grid">
              {LANGUAGE_OPTIONS.map((lang) => {
                const isSelected = currentLanguage === lang.code;
                return (
                  <button
                    key={lang.code}
                    type="button"
                    className={`settings-lang-tile ${isSelected ? 'active' : ''}`}
                    onClick={() => onSelectLanguage(lang.code)}
                  >
                    <div className="settings-lang-tile-left">
                      <div className={`settings-lang-radio ${isSelected ? 'checked' : ''}`}>
                        {isSelected && <Check size={14} />}
                      </div>
                      <div>
                        <div className="settings-lang-native">{lang.nativeLabel}</div>
                        <div className="settings-lang-english">{lang.label}</div>
                      </div>
                    </div>
                    {isSelected && (
                      <span className="settings-active-badge">Active</span>
                    )}
                  </button>
                );
              })}
            </div>
          </div>

          {/* 3. Voice Output Preference */}
          <div className="settings-group-card">
            <div className="settings-group-title">
              {voiceEnabled ? <Volume2 size={18} /> : <VolumeX size={18} />}
              <span>{t('voiceFeedback')}</span>
            </div>
            <div className="settings-toggle-row">
              <div className="settings-toggle-text">
                <div className="settings-toggle-title">
                  {voiceEnabled ? t('voiceOn') : t('voiceOff')}
                </div>
                <div className="settings-toggle-sub">
                  {t('voiceFeedbackSub')}
                </div>
              </div>
              <button
                type="button"
                className={`settings-switch ${voiceEnabled ? 'on' : 'off'}`}
                onClick={onToggleVoice}
                role="switch"
                aria-checked={voiceEnabled}
              >
                <span className="settings-switch-thumb" />
              </button>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="settings-modal-footer">
          <button
            type="button"
            className="btn-settings-done"
            onClick={onClose}
          >
            <CheckCircle2 size={18} />
            <span>{t('saveDone')}</span>
          </button>
        </div>
      </div>
    </div>
  );
}

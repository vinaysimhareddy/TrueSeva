import React from 'react';
import { Mic, MicOff, Square } from 'lucide-react';

export default function MicButton({ isListening, onClick, disabled, error }) {
  return (
    <div className="mic-container">
      {/* Animated ripple rings when listening */}
      {isListening && (
        <>
          <div className="mic-pulse ring-1" />
          <div className="mic-pulse ring-2" />
        </>
      )}

      <button
        type="button"
        className={`mic-button ${isListening ? 'listening' : ''} ${error ? 'has-error' : ''}`}
        onClick={onClick}
        disabled={disabled}
        aria-label={isListening ? 'रोकें (Stop listening)' : 'बोलना शुरू करें (Start speaking)'}
      >
        {isListening ? (
          <Square className="mic-icon stop-icon" size={34} />
        ) : (
          <Mic className="mic-icon" size={40} />
        )}
      </button>

      <div className="mic-label-wrapper">
        {isListening ? (
          <div className="listening-badge">
            <span className="live-dot"></span>
            <span>सुन रहे हैं... (Listening...)</span>
          </div>
        ) : (
          <p className="mic-hint-text">माइक दबाकर बोलें (Tap mic to speak)</p>
        )}
      </div>
    </div>
  );
}

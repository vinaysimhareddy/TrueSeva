import React, { useState, useEffect } from 'react';
import { fetchApplications } from '../services/api';
import {
  FileText,
  Calendar,
  User,
  Phone,
  MapPin,
  Award,
  Users,
  CheckCircle2,
  RefreshCw,
  ArrowLeft,
  ChevronRight,
  Download,
  X,
  Database,
  Loader2
} from 'lucide-react';

const langNameMap = {
  hi: 'हिन्दी (Hindi)',
  en: 'English',
  hinglish: 'Hinglish',
  ta: 'தமிழ் (Tamil)',
  te: 'తెలుగు (Telugu)',
};

export default function MyApplications({ onBackToVoice }) {
  const [applications, setApplications] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedApp, setSelectedApp] = useState(null);

  const loadData = async () => {
    setIsLoading(true);
    const data = await fetchApplications();
    setApplications(data);
    setIsLoading(false);
  };

  useEffect(() => {
    loadData();
  }, []);

  const formatDate = (isoString) => {
    if (!isoString) return 'हाल ही में (Recently)';
    try {
      const d = new Date(isoString);
      return d.toLocaleDateString('hi-IN', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch (e) {
      return isoString;
    }
  };

  return (
    <div className="history-view">
      {/* Top Bar */}
      <div className="history-header">
        <button
          type="button"
          className="back-btn"
          onClick={onBackToVoice}
          title="वापस जाएं (Back)"
        >
          <ArrowLeft size={18} />
          <span>मुख्य पृष्ठ</span>
        </button>

        <h2 className="history-title">मेरे आवेदन (My Applications)</h2>

        <button
          type="button"
          className="refresh-btn"
          onClick={loadData}
          disabled={isLoading}
          title="रिफ्रेश करें"
        >
          <RefreshCw size={16} className={isLoading ? 'spinner' : ''} />
        </button>
      </div>

      <div className="db-source-tag">
        <Database size={13} />
        <span>Live MongoDB Atlas Database • कुल आवेदन: {applications.length}</span>
      </div>

      {/* Main List */}
      <div className="history-content">
        {isLoading ? (
          <div className="history-loading">
            <Loader2 size={24} className="spinner" />
            <p>डेटाबेस से आवेदन लोड हो रहे हैं...</p>
          </div>
        ) : applications.length === 0 ? (
          <div className="empty-history-card">
            <FileText size={40} className="empty-icon" />
            <h3>कोई आवेदन नहीं मिला</h3>
            <p>आपने अभी तक बोलकर कोई फॉर्म सबमिट नहीं किया है।</p>
            <button
              type="button"
              className="start-form-btn"
              onClick={onBackToVoice}
            >
              🎙️ अभी बोलकर फॉर्म भरें
            </button>
          </div>
        ) : (
          <div className="apps-list">
            {applications.map((app, index) => (
              <div
                key={app.application_number || index}
                className="app-card"
                onClick={() => setSelectedApp(app)}
              >
                <div className="app-card-top">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span className="form-type-pill">
                      {app.form_type === 'INCOME_CERTIFICATE'
                        ? 'Income Certificate'
                        : app.form_type === 'CASTE_CERTIFICATE'
                        ? 'Caste Certificate'
                        : 'NEET 2026'}
                    </span>
                    {app.language && (
                      <span className="app-lang-pill">
                        🌐 {langNameMap[app.language] || app.language}
                      </span>
                    )}
                  </div>
                  <span className="status-pill-success">
                    <CheckCircle2 size={12} />
                    <span>जमा हुआ</span>
                  </span>
                </div>

                <h3 className="app-card-number">{app.application_number}</h3>

                <div className="app-card-details">
                  <div className="app-detail-item">
                    <User size={14} className="text-slate-400" />
                    <span>{app.full_name || '—'}</span>
                  </div>
                  <div className="app-detail-item">
                    <Calendar size={14} className="text-slate-400" />
                    <span>{formatDate(app.timestamp)}</span>
                  </div>
                </div>

                <div className="app-card-footer">
                  <span className="view-details-hint">पूरा विवरण देखें</span>
                  <ChevronRight size={15} />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Full Details Modal */}
      {selectedApp && (
        <div className="modal-overlay" onClick={() => setSelectedApp(null)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <div className="modal-title-box">
                <span className="modal-badge">आवेदन रसीद (Application Receipt)</span>
                <h3 className="modal-app-no">{selectedApp.application_number}</h3>
              </div>
              <button
                type="button"
                className="close-modal-btn"
                onClick={() => setSelectedApp(null)}
              >
                <X size={18} />
              </button>
            </div>

            <div className="modal-body">
              <div className="modal-row">
                <span className="modal-label">उम्मीदवार का नाम (Name):</span>
                <span className="modal-val">{selectedApp.full_name || '—'}</span>
              </div>
              {selectedApp.father_name && (
                <div className="modal-row">
                  <span className="modal-label">पिता/पति का नाम (Father/Husband):</span>
                  <span className="modal-val">{selectedApp.father_name}</span>
                </div>
              )}
              {selectedApp.sub_caste && (
                <div className="modal-row">
                  <span className="modal-label">उप-जाति (Sub-Caste):</span>
                  <span className="modal-val">{selectedApp.sub_caste}</span>
                </div>
              )}
              {selectedApp.annual_income && (
                <div className="modal-row">
                  <span className="modal-label">वार्षिक आय (Income):</span>
                  <span className="modal-val">{selectedApp.annual_income}</span>
                </div>
              )}
              {selectedApp.dob && (
                <div className="modal-row">
                  <span className="modal-label">जन्म तिथि / उम्र (DOB):</span>
                  <span className="modal-val">{selectedApp.dob}</span>
                </div>
              )}
              {selectedApp.gender && (
                <div className="modal-row">
                  <span className="modal-label">जेंडर (Gender):</span>
                  <span className="modal-val">{selectedApp.gender}</span>
                </div>
              )}
              <div className="modal-row">
                <span className="modal-label">श्रेणी (Category):</span>
                <span className="modal-val">{selectedApp.category || '—'}</span>
              </div>
              {(selectedApp.state || selectedApp.district) && (
                <div className="modal-row">
                  <span className="modal-label">स्थान / राज्य (District/State):</span>
                  <span className="modal-val">{selectedApp.district || selectedApp.state}</span>
                </div>
              )}
              <div className="modal-row">
                <span className="modal-label">मोबाइल नंबर (Mobile):</span>
                <span className="modal-val">{selectedApp.mobile || '—'}</span>
              </div>
              <div className="modal-row">
                <span className="modal-label">आवेदन का प्रकार (Form):</span>
                <span className="modal-val">{selectedApp.form_type || 'NEET_2026'}</span>
              </div>
              <div className="modal-row">
                <span className="modal-label">आवेदन भाषा (Language):</span>
                <span className="modal-val">{langNameMap[selectedApp.language] || selectedApp.language || 'हिन्दी'}</span>
              </div>
              <div className="modal-row">
                <span className="modal-label">जमा करने की तारीख (Date):</span>
                <span className="modal-val">{formatDate(selectedApp.timestamp)}</span>
              </div>
              <div className="modal-row">
                <span className="modal-label">स्थिति (Status):</span>
                <span className="modal-val status-text-success">✓ सबमिट हो चुका है (SUBMITTED)</span>
              </div>
            </div>

            <div className="modal-footer">
              <button
                type="button"
                className="modal-print-btn"
                onClick={() => window.print()}
              >
                <Download size={15} />
                <span>प्रिंट / डाउनलोड करें</span>
              </button>
              <button
                type="button"
                className="modal-close-btn"
                onClick={() => setSelectedApp(null)}
              >
                बंद करें
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

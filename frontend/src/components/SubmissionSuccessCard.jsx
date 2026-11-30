import React from 'react';
import { CheckCircle2, Download, RotateCcw, ShieldCheck, Database, FolderCheck } from 'lucide-react';

export default function SubmissionSuccessCard({
  applicationNumber,
  collectedData,
  onReset,
  onViewHistory
}) {
  const isIncomeForm = collectedData.form_type === 'INCOME_CERTIFICATE';
  const isCasteForm = collectedData.form_type === 'CASTE_CERTIFICATE';

  return (
    <div className="success-receipt-card">
      <div className="receipt-banner">
        <div className="receipt-badge">
          <ShieldCheck size={16} />
          <span>TrueSeva Verified Citizen DPI</span>
        </div>
        <div className="receipt-icon-circle">
          <CheckCircle2 size={44} className="receipt-check" />
        </div>
        <h2 className="receipt-title">
          {isCasteForm
            ? 'जाति प्रमाण पत्र आवेदन सफल!'
            : isIncomeForm
            ? 'आय प्रमाण पत्र आवेदन सफल!'
            : 'NEET 2026 आवेदन सफल!'}
        </h2>
        <p className="receipt-subtitle">
          साइबर कैफ़े जाने की कोई ज़रूरत नहीं पड़ी, घर बैठे आवाज़ से हुआ काम
        </p>

        <div className="db-sync-badge">
          <Database size={13} />
          <span>MongoDB Atlas: 'applications' collection में सुरक्षित</span>
        </div>
      </div>

      <div className="app-no-box">
        <span className="app-no-label">Application Number (आवेदन संख्या):</span>
        <span className="app-no-value">{applicationNumber}</span>
      </div>

      <div className="receipt-details-table">
        <h4 className="table-header">जमा किए गए विवरण (Submitted Details)</h4>

        <div className="receipt-row">
          <span className="receipt-label">पूरा नाम (Candidate Name):</span>
          <span className="receipt-val">{collectedData.full_name || '—'}</span>
        </div>

        {isCasteForm ? (
          <>
            <div className="receipt-row">
              <span className="receipt-label">पिता का नाम (Father Name):</span>
              <span className="receipt-val">{collectedData.father_name || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">श्रेणी (Category):</span>
              <span className="receipt-val">{collectedData.category || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">उप-जाति (Sub-Caste):</span>
              <span className="receipt-val">{collectedData.sub_caste || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">स्थान / जिला (District):</span>
              <span className="receipt-val">{collectedData.district || '—'}</span>
            </div>
          </>
        ) : isIncomeForm ? (
          <>
            <div className="receipt-row">
              <span className="receipt-label">पिता/पति का नाम (Father/Husband):</span>
              <span className="receipt-val">{collectedData.father_name || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">वार्षिक पारिवारिक आय (Income):</span>
              <span className="receipt-val">{collectedData.annual_income || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">व्यवसाय (Occupation):</span>
              <span className="receipt-val">{collectedData.occupation || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">स्थान / जिला (District):</span>
              <span className="receipt-val">{collectedData.district || '—'}</span>
            </div>
          </>
        ) : (
          <>
            <div className="receipt-row">
              <span className="receipt-label">जन्म तिथि (Date of Birth):</span>
              <span className="receipt-val">{collectedData.dob || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">जेंडर (Gender):</span>
              <span className="receipt-val">{collectedData.gender || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">श्रेणी (Category):</span>
              <span className="receipt-val">{collectedData.category || '—'}</span>
            </div>
            <div className="receipt-row">
              <span className="receipt-label">गृह राज्य (State):</span>
              <span className="receipt-val">{collectedData.state || '—'}</span>
            </div>
          </>
        )}

        <div className="receipt-row">
          <span className="receipt-label">मोबाइल (Mobile):</span>
          <span className="receipt-val">{collectedData.phone || collectedData.mobile || '—'}</span>
        </div>
      </div>

      <div className="receipt-actions">
        {onViewHistory && (
          <button
            type="button"
            className="receipt-btn-history"
            onClick={onViewHistory}
          >
            <FolderCheck size={16} />
            <span>मेरे सभी आवेदन देखें (My Applications)</span>
          </button>
        )}

        <button
          type="button"
          className="receipt-btn-primary"
          onClick={() => window.print()}
        >
          <Download size={16} />
          <span>रसीद प्रिंट / डाउनलोड करें (Receipt)</span>
        </button>

        <button
          type="button"
          className="receipt-btn-secondary"
          onClick={onReset}
        >
          <RotateCcw size={16} />
          <span>नया फॉर्म भरें (New Application)</span>
        </button>
      </div>
    </div>
  );
}

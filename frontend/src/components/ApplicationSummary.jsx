import React from 'react';
import {
  Check,
  Clock,
  User,
  Calendar,
  Users,
  Award,
  MapPin,
  Phone,
  Briefcase,
  IndianRupee,
  Home
} from 'lucide-react';

export default function ApplicationSummary({ collectedData, currentState, pendingValue, formType }) {
  const isIncomeForm = formType === 'INCOME_CERTIFICATE' || collectedData.form_type === 'INCOME_CERTIFICATE';
  const isCasteForm = formType === 'CASTE_CERTIFICATE' || collectedData.form_type === 'CASTE_CERTIFICATE';

  const neetFields = [
    {
      key: 'full_name',
      labelHindi: 'पूरा नाम',
      labelEnglish: 'Full Name',
      icon: User,
      activeStates: ['COLLECTING_NAME', 'CONFIRMING_NAME'],
    },
    {
      key: 'dob',
      labelHindi: 'जन्म तिथि',
      labelEnglish: 'Date of Birth',
      icon: Calendar,
      activeStates: ['COLLECTING_DOB', 'CONFIRMING_DOB'],
    },
    {
      key: 'gender',
      labelHindi: 'जेंडर',
      labelEnglish: 'Gender',
      icon: Users,
      activeStates: ['COLLECTING_GENDER', 'CONFIRMING_GENDER'],
    },
    {
      key: 'category',
      labelHindi: 'श्रेणी (Category)',
      labelEnglish: 'Category',
      icon: Award,
      activeStates: ['COLLECTING_CATEGORY', 'CONFIRMING_CATEGORY'],
    },
    {
      key: 'state',
      labelHindi: 'गृह राज्य (State)',
      labelEnglish: 'Domicile State',
      icon: MapPin,
      activeStates: ['COLLECTING_STATE', 'CONFIRMING_STATE'],
    },
    {
      key: 'phone',
      labelHindi: 'मोबाइल नंबर',
      labelEnglish: 'Mobile Number',
      icon: Phone,
      activeStates: ['COLLECTING_PHONE', 'CONFIRMING_PHONE'],
    },
  ];

  const incomeFields = [
    {
      key: 'full_name',
      labelHindi: 'आवेदक का नाम',
      labelEnglish: 'Applicant Name',
      icon: User,
      activeStates: ['INC_COLLECTING_NAME', 'INC_CONFIRM_NAME'],
    },
    {
      key: 'father_name',
      labelHindi: 'पिता / पति का नाम',
      labelEnglish: 'Father/Husband Name',
      icon: Users,
      activeStates: ['INC_COLLECTING_FATHER', 'INC_CONFIRM_FATHER'],
    },
    {
      key: 'annual_income',
      labelHindi: 'वार्षिक पारिवारिक आय',
      labelEnglish: 'Annual Income',
      icon: IndianRupee,
      activeStates: ['INC_COLLECTING_INCOME', 'INC_CONFIRM_INCOME'],
    },
    {
      key: 'occupation',
      labelHindi: 'व्यवसाय / आजीविका',
      labelEnglish: 'Occupation',
      icon: Briefcase,
      activeStates: ['INC_COLLECTING_OCCUPATION', 'INC_CONFIRM_OCCUPATION'],
    },
    {
      key: 'district',
      labelHindi: 'जिला एवं राज्य',
      labelEnglish: 'District & State',
      icon: Home,
      activeStates: ['INC_COLLECTING_DISTRICT', 'INC_CONFIRM_DISTRICT'],
    },
    {
      key: 'phone',
      labelHindi: 'मोबाइल नंबर',
      labelEnglish: 'Mobile Number',
      icon: Phone,
      activeStates: ['INC_COLLECTING_PHONE', 'INC_CONFIRM_PHONE'],
    },
  ];

  const casteFields = [
    {
      key: 'full_name',
      labelHindi: 'आवेदक का नाम',
      labelEnglish: 'Applicant Name',
      icon: User,
      activeStates: ['CAS_COLLECTING_NAME', 'CAS_CONFIRM_NAME'],
    },
    {
      key: 'father_name',
      labelHindi: 'पिता का नाम',
      labelEnglish: 'Father Name',
      icon: Users,
      activeStates: ['CAS_COLLECTING_FATHER', 'CAS_CONFIRM_FATHER'],
    },
    {
      key: 'category',
      labelHindi: 'आरक्षण श्रेणी',
      labelEnglish: 'Category (SC/ST/OBC/General)',
      icon: Award,
      activeStates: ['CAS_COLLECTING_CATEGORY', 'CAS_CONFIRM_CATEGORY'],
    },
    {
      key: 'sub_caste',
      labelHindi: 'उप-जाति',
      labelEnglish: 'Sub-Caste / Community',
      icon: Users,
      activeStates: ['CAS_COLLECTING_SUBCASTE', 'CAS_CONFIRM_SUBCASTE'],
    },
    {
      key: 'district',
      labelHindi: 'जिला एवं राज्य',
      labelEnglish: 'District & State',
      icon: MapPin,
      activeStates: ['CAS_COLLECTING_DISTRICT', 'CAS_CONFIRM_DISTRICT'],
    },
    {
      key: 'phone',
      labelHindi: 'मोबाइल नंबर',
      labelEnglish: 'Mobile Number',
      icon: Phone,
      activeStates: ['CAS_COLLECTING_PHONE', 'CAS_CONFIRM_PHONE'],
    },
  ];

  const fields = isCasteForm ? casteFields : isIncomeForm ? incomeFields : neetFields;

  if (currentState === 'INIT' && Object.keys(collectedData).length === 0) {
    return null;
  }

  const badgeText = isCasteForm
    ? 'Caste Certificate (जाति प्रमाण)'
    : isIncomeForm
    ? 'Income Certificate (आय प्रमाण)'
    : 'NEET 2026 Form';

  return (
    <div className="summary-card">
      <div className="summary-header">
        <span className="summary-badge">{badgeText}</span>
        <h3 className="summary-title">आवेदन सारांश (Application Details)</h3>
      </div>

      <div className="summary-list">
        {fields.map((field, idx) => {
          const value = collectedData[field.key];
          const isCurrent = field.activeStates.includes(currentState);

          return (
            <div
              key={field.key}
              className={`summary-item ${value ? 'completed' : isCurrent ? 'active' : 'pending'}`}
            >
              <div className="item-icon-col">
                {value ? (
                  <span className="check-badge">
                    <Check size={14} />
                  </span>
                ) : isCurrent ? (
                  <span className="current-badge">
                    <Clock size={14} className="pulse-icon" />
                  </span>
                ) : (
                  <span className="number-badge">{idx + 1}</span>
                )}
              </div>

              <div className="item-content-col">
                <div className="item-label-row">
                  <span className="field-name-hi">{field.labelHindi}</span>
                  <span className="field-name-en">({field.labelEnglish})</span>
                </div>

                <div className="item-val-row">
                  {value ? (
                    <span className="field-value-filled">{value}</span>
                  ) : isCurrent && pendingValue ? (
                    <span className="field-value-confirming">
                      “{pendingValue}” (पुष्टि की जा रही है...)
                    </span>
                  ) : isCurrent ? (
                    <span className="field-value-waiting">बोलकर बताएं...</span>
                  ) : (
                    <span className="field-value-empty">—</span>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

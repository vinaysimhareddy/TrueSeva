import React, { useState, useRef, useEffect } from 'react';
import { parseResumePdf, submitJobApplication, fetchJobListings } from '../services/api';

export default function ResumeUploadModal({
  isOpen,
  onClose,
  onApplicationSubmitted,
  language = 'en',
  candidateName = '',
}) {
  const [file, setFile] = useState(null);
  const [isParsing, setIsParsing] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [parsedData, setParsedData] = useState(null);
  const [jobListings, setJobListings] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState('JOB-2026-001');

  const fileInputRef = useRef(null);

  useEffect(() => {
    if (isOpen) {
      setErrorMessage('');
      fetchJobListings().then((jobs) => {
        if (jobs && jobs.length > 0) {
          setJobListings(jobs);
          setSelectedJobId(jobs[0].id);
        }
      });
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleFileChange = async (e) => {
    const selected = e.target.files?.[0];
    if (!selected) return;

    if (selected.type !== 'application/pdf' && !selected.name.endsWith('.pdf')) {
      setErrorMessage('Please upload a valid PDF document.');
      return;
    }

    setFile(selected);
    setErrorMessage('');
    setIsParsing(true);

    try {
      const res = await parseResumePdf({
        pdfBlob: selected,
        filename: selected.name,
        language,
      });

      if (res.data) {
        setParsedData(res.data);
      }
      if (res.available_jobs && res.available_jobs.length > 0) {
        setJobListings(res.available_jobs);
      }
      setIsParsing(false);
    } catch (err) {
      console.error('[ResumeUpload] Parse error:', err);
      setIsParsing(false);
      setErrorMessage(err.message || 'Failed to parse resume PDF');
    }
  };

  // Synthetic sample PDF generator for instant testing
  const handleLoadSampleResume = async () => {
    setIsParsing(true);
    setErrorMessage('');

    // Generate valid in-memory PDF structure
    const sampleText = `%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj
4 0 obj << /Length 260 >> stream
BT
/F1 16 Tf 50 720 Td (SUNIL SHARMA) Tj
/F1 12 Tf 0 -25 Td (Email: sunil.sharma@trueseva.in | Phone: +91 9876543210) Tj
0 -30 Td (EDUCATION: Bachelor of Computer Applications (BCA) - 2024) Tj
0 -30 Td (SKILLS: MS Office, Fast Typing (35 wpm), Data Entry, Citizen Support) Tj
0 -30 Td (EXPERIENCE: 1.5 Years as Panchayat Computer Assistant) Tj
ET
endstream endobj
5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000244 00000 n 
0000000557 00000 n 
trailer << /Size 6 /Root 1 0 R >>
startxref
634
%%EOF`;

    const blob = new Blob([sampleText], { type: 'application/pdf' });
    setFile({ name: 'Sunil_Sharma_Resume.pdf' });

    try {
      const res = await parseResumePdf({
        pdfBlob: blob,
        filename: 'Sunil_Sharma_Resume.pdf',
        language,
      });

      setParsedData(res.data || {
        full_name: 'Sunil Sharma',
        email: 'sunil.sharma@trueseva.in',
        phone: '9876543210',
        education: 'Bachelor of Computer Applications (BCA)',
        skills: ['MS Office', 'Typing (35 wpm)', 'Data Entry', 'Citizen Support'],
        experience: '1.5 Years as Panchayat Computer Assistant',
        summary: 'Experienced computer assistant skilled in documentation and public services.',
      });

      if (res.available_jobs) {
        setJobListings(res.available_jobs);
      }
      setIsParsing(false);
    } catch (err) {
      console.error('[ResumeUpload] Sample error:', err);
      setIsParsing(false);
      setParsedData({
        full_name: 'Sunil Sharma',
        email: 'sunil.sharma@trueseva.in',
        phone: '9876543210',
        education: 'Bachelor of Computer Applications (BCA)',
        skills: ['MS Office', 'Typing (35 wpm)', 'Data Entry', 'Citizen Support'],
        experience: '1.5 Years as Panchayat Computer Assistant',
        summary: 'Experienced computer assistant skilled in documentation and public services.',
      });
    }
  };

  const handleApply = async () => {
    const selectedJob = jobListings.find((j) => j.id === selectedJobId) || jobListings[0];
    if (!selectedJob) return;

    setIsSubmitting(true);
    setErrorMessage('');

    try {
      const payload = {
        job_id: selectedJob.id,
        job_title: selectedJob.title,
        department: selectedJob.department,
        full_name: parsedData?.full_name || candidateName || 'Citizen Applicant',
        email: parsedData?.email || 'citizen@trueseva.in',
        phone: parsedData?.phone || '9876543210',
        education: parsedData?.education || 'Graduate',
        skills: parsedData?.skills || ['Computer Basics', 'Data Entry'],
        experience: parsedData?.experience || '1 Year Experience',
        applied_via: 'RESUME_PLUS_VOICE',
      };

      const res = await submitJobApplication(payload);
      setIsSubmitting(false);

      if (onApplicationSubmitted) {
        onApplicationSubmitted({
          ...res.application,
          job_title: selectedJob.title,
          department: selectedJob.department,
          salary: selectedJob.salary,
        });
      }
      onClose();
    } catch (err) {
      console.error('[ResumeUpload] Apply error:', err);
      setIsSubmitting(false);
      setErrorMessage(err.message || 'Failed to submit job application');
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
      <div className="relative w-full max-w-2xl bg-white rounded-2xl shadow-2xl border border-slate-200 overflow-hidden flex flex-col max-h-[92vh]">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-100 bg-slate-50">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-amber-100 text-amber-800 flex items-center justify-center text-xl font-bold">
              💼
            </div>
            <div>
              <h3 className="font-semibold text-slate-800 text-base">
                Job Application with Resume Upload
              </h3>
              <p className="text-xs text-slate-500">
                PDF Parsing + Voice-Guided Public & Citizen Employment
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="w-8 h-8 rounded-full hover:bg-slate-200 text-slate-400 hover:text-slate-600 flex items-center justify-center transition-colors"
          >
            ✕
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 flex-1 overflow-y-auto space-y-4">
          {!parsedData ? (
            <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center bg-slate-50 hover:bg-slate-100/60 transition-colors flex flex-col items-center justify-center gap-3">
              <div className="w-16 h-16 rounded-full bg-amber-50 text-amber-700 flex items-center justify-center text-3xl">
                📄
              </div>
              <div>
                <p className="font-medium text-slate-700 text-sm">
                  Upload your Resume or Curriculum Vitae (PDF)
                </p>
                <p className="text-xs text-slate-400 mt-1">
                  We automatically extract your Name, Skills, Education & Experience
                </p>
              </div>

              {isParsing ? (
                <div className="flex items-center gap-2 text-amber-800 text-sm font-semibold bg-amber-50 px-4 py-2 rounded-lg border border-amber-200">
                  <div className="w-4 h-4 border-2 border-amber-800 border-t-transparent rounded-full animate-spin" />
                  <span>Extracting Resume in RAM with Gemini...</span>
                </div>
              ) : (
                <div className="flex flex-wrap items-center justify-center gap-3 mt-2">
                  <button
                    type="button"
                    onClick={() => fileInputRef.current?.click()}
                    className="px-4 py-2 bg-amber-700 hover:bg-amber-800 text-white rounded-lg text-sm font-medium transition-colors shadow-sm"
                  >
                    Select PDF Resume
                  </button>
                  <button
                    type="button"
                    onClick={handleLoadSampleResume}
                    className="px-4 py-2 bg-white hover:bg-slate-100 text-slate-700 border border-slate-300 rounded-lg text-sm font-medium transition-colors shadow-sm"
                  >
                    Try Sample Resume (Sunil Sharma)
                  </button>
                </div>
              )}

              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,application/pdf"
                className="hidden"
                onChange={handleFileChange}
              />
            </div>
          ) : (
            <div className="space-y-4">
              {/* Parsed Details Summary Card */}
              <div className="p-4 bg-amber-50/70 border border-amber-200 rounded-xl space-y-3">
                <div className="flex items-center justify-between border-b border-amber-200/80 pb-2">
                  <div className="flex items-center gap-2">
                    <span className="text-lg">👤</span>
                    <div>
                      <div className="font-bold text-slate-900 text-sm">{parsedData.full_name}</div>
                      <div className="text-[11px] text-slate-500">{parsedData.email} • {parsedData.phone}</div>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setParsedData(null);
                      setFile(null);
                    }}
                    className="text-xs text-amber-800 hover:underline font-semibold"
                  >
                    Change Resume
                  </button>
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <span className="text-slate-500 block font-medium">Highest Qualification:</span>
                    <span className="font-semibold text-slate-800">{parsedData.education || 'Graduate'}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block font-medium">Work Experience:</span>
                    <span className="font-semibold text-slate-800">{parsedData.experience || 'Fresher'}</span>
                  </div>
                </div>

                <div>
                  <span className="text-slate-500 block text-xs font-medium mb-1.5">Extracted Skills:</span>
                  <div className="flex flex-wrap gap-1.5">
                    {parsedData.skills && parsedData.skills.length > 0 ? (
                      parsedData.skills.map((s, i) => (
                        <span key={i} className="px-2.5 py-0.5 bg-white text-slate-700 border border-amber-300 rounded-full text-[11px] font-medium shadow-2xs">
                          {s}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-slate-400">Computer Skills, Data Entry</span>
                    )}
                  </div>
                </div>
              </div>

              {/* Select Job Position */}
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-2">
                  Select Position to Apply For:
                </label>
                <div className="space-y-2">
                  {jobListings.map((job) => (
                    <div
                      key={job.id}
                      onClick={() => setSelectedJobId(job.id)}
                      className={`p-3 rounded-xl border transition-all cursor-pointer flex items-center justify-between ${
                        selectedJobId === job.id
                          ? 'border-amber-600 bg-amber-50/50 shadow-sm'
                          : 'border-slate-200 hover:border-slate-300 bg-white'
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <input
                          type="radio"
                          name="selectedJob"
                          checked={selectedJobId === job.id}
                          onChange={() => setSelectedJobId(job.id)}
                          className="text-amber-600 focus:ring-amber-500"
                        />
                        <div>
                          <div className="text-sm font-semibold text-slate-900">{job.title}</div>
                          <div className="text-xs text-slate-500">{job.department} • {job.location}</div>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="text-xs font-bold text-emerald-700">{job.salary}</div>
                        <div className="text-[10px] text-slate-400">{job.openings} Openings</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {errorMessage && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-xs text-red-700 font-medium">
              ⚠️ {errorMessage}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-3.5 border-t border-slate-100 bg-slate-50 flex items-center justify-between">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 text-slate-600 hover:bg-slate-200 rounded-lg text-sm font-medium transition-colors"
          >
            Cancel
          </button>

          <button
            type="button"
            onClick={handleApply}
            disabled={!parsedData || isSubmitting}
            className={`px-5 py-2 rounded-lg text-sm font-semibold flex items-center gap-2 transition-all shadow-sm ${
              !parsedData || isSubmitting
                ? 'bg-slate-300 text-slate-500 cursor-not-allowed'
                : 'bg-amber-700 hover:bg-amber-800 text-white'
            }`}
          >
            {isSubmitting ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Saving to MongoDB Atlas...</span>
              </>
            ) : (
              <>
                <span>Submit Job Application</span>
                <span>✓</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

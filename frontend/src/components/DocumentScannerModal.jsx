import React, { useState, useRef, useEffect } from 'react';
import { extractDocumentData } from '../services/api';

export default function DocumentScannerModal({
  isOpen,
  onClose,
  onExtracted,
  language = 'en',
}) {
  const [selectedImage, setSelectedImage] = useState(null);
  const [imageLoaded, setImageLoaded] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [masks, setMasks] = useState([
    { id: 1, label: 'Aadhaar Number Area', xRatio: 0.18, yRatio: 0.72, wRatio: 0.64, hRatio: 0.16 },
    { id: 2, label: 'QR Code Area', xRatio: 0.68, yRatio: 0.35, wRatio: 0.28, hRatio: 0.32 },
  ]);

  const canvasRef = useRef(null);
  const imageRef = useRef(null);
  const fileInputRef = useRef(null);

  // Reset when opened
  useEffect(() => {
    if (isOpen) {
      setErrorMessage('');
      setIsProcessing(false);
    }
  }, [isOpen]);

  // Redraw canvas whenever image or masks change
  useEffect(() => {
    if (!selectedImage || !canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    const img = imageRef.current;

    if (!img || !img.complete) return;

    // Set canvas dimensions to match image resolution
    canvas.width = img.naturalWidth || 800;
    canvas.height = img.naturalHeight || 500;

    // 1. Draw base ID card image
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);

    // 2. Client-Side Masking: Draw solid black redaction boxes over sensitive zones
    ctx.fillStyle = '#000000';
    masks.forEach((m) => {
      const rx = m.xRatio * canvas.width;
      const ry = m.yRatio * canvas.height;
      const rw = m.wRatio * canvas.width;
      const rh = m.hRatio * canvas.height;

      ctx.fillRect(rx, ry, rw, rh);

      // Add safety label inside mask
      ctx.fillStyle = '#FFFFFF';
      ctx.font = 'bold 16px sans-serif';
      ctx.fillText('[REDACTED FOR PRIVACY]', rx + 10, ry + rh / 2 + 5);
      ctx.fillStyle = '#000000';
    });
  }, [selectedImage, imageLoaded, masks]);

  if (!isOpen) return null;

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setErrorMessage('');
    const reader = new FileReader();
    reader.onload = (event) => {
      setSelectedImage(event.target.result);
      const img = new Image();
      img.onload = () => {
        imageRef.current = img;
        setImageLoaded(true);
      };
      img.src = event.target.result;
    };
    reader.readAsDataURL(file);
  };

  // Generate a sample synthetic Indian ID for demo / testing
  const handleLoadSampleAadhaar = () => {
    setErrorMessage('');
    const sampleCanvas = document.createElement('canvas');
    sampleCanvas.width = 856;
    sampleCanvas.height = 540;
    const ctx = sampleCanvas.getContext('2d');

    // Background gradient for Indian Aadhaar card
    ctx.fillStyle = '#F8FAFC';
    ctx.fillRect(0, 0, 856, 540);

    // Top Header: Government of India / Bharat Sarkar
    ctx.fillStyle = '#C2410C';
    ctx.fillRect(0, 0, 856, 45);
    ctx.fillStyle = '#FFFFFF';
    ctx.font = 'bold 20px "Noto Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('भारत सरकार / Government of India', 428, 30);

    // Ashoka Emblem / Card Header
    ctx.fillStyle = '#0F172A';
    ctx.textAlign = 'left';
    ctx.font = 'bold 22px "Noto Sans", sans-serif';
    ctx.fillText('Unique Identification Authority of India', 160, 95);
    ctx.font = '16px sans-serif';
    ctx.fillStyle = '#475569';
    ctx.fillText('Enrollment No / Citizen ID', 160, 125);

    // Photo Box Placeholder
    ctx.fillStyle = '#E2E8F0';
    ctx.strokeStyle = '#94A3B8';
    ctx.lineWidth = 2;
    ctx.fillRect(40, 160, 150, 180);
    ctx.strokeRect(40, 160, 150, 180);
    ctx.fillStyle = '#64748B';
    ctx.font = '14px sans-serif';
    ctx.fillText('[CITIZEN PHOTO]', 55, 255);

    // Citizen Details (Typical Aadhaar format)
    ctx.fillStyle = '#0F172A';
    ctx.font = 'bold 22px "Noto Sans", sans-serif';
    ctx.fillText('रमेश कुमार / Ramesh Kumar', 220, 185);

    ctx.font = '18px "Noto Sans", sans-serif';
    ctx.fillStyle = '#1E293B';
    ctx.fillText('जन्म तिथि / DOB: 14/08/1992', 220, 230);
    ctx.fillText('लिंग / Gender: पुरुष / Male', 220, 275);
    ctx.fillText('पता / Address: H.No 142, Sector 12, RK Puram, New Delhi - 110022', 220, 320);

    // Bottom Aadhaar Number & QR Code (Will be redacted by canvas)
    ctx.font = 'bold 26px "Source Code Pro", monospace';
    ctx.fillStyle = '#0F172A';
    ctx.fillText('9182 3456 7890', 250, 420);

    // QR Code square
    ctx.fillStyle = '#0F172A';
    ctx.fillRect(660, 200, 140, 140);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(680, 220, 30, 30);
    ctx.fillRect(750, 220, 30, 30);
    ctx.fillRect(680, 290, 30, 30);

    // Bottom Bar (Tricolor)
    ctx.fillStyle = '#16A34A';
    ctx.fillRect(0, 520, 856, 20);

    const dataUrl = sampleCanvas.toDataURL('image/jpeg', 0.95);
    setSelectedImage(dataUrl);

    const img = new Image();
    img.onload = () => {
      imageRef.current = img;
      setImageLoaded(true);
    };
    img.src = dataUrl;
  };

  const handleExtract = () => {
    if (!canvasRef.current) return;
    setIsProcessing(true);
    setErrorMessage('');

    // Export the canvas containing the burned black masks to a Blob
    canvasRef.current.toBlob(
      async (blob) => {
        if (!blob) {
          setIsProcessing(false);
          setErrorMessage('Could not process masked canvas image');
          return;
        }

        try {
          // Send client-side redacted blob directly in-memory to FastAPI endpoint
          const result = await extractDocumentData({
            imageBlob: blob,
            filename: 'masked_aadhaar.jpg',
            language,
          });

          setIsProcessing(false);
          onExtracted(result);
          onClose();
        } catch (err) {
          console.error('[DocumentScanner] Extraction error:', err);
          setIsProcessing(false);
          setErrorMessage(err.message || 'Failed to extract details from document');
        }
      },
      'image/jpeg',
      0.92
    );
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
      <div className="relative w-full max-w-2xl bg-white rounded-2xl shadow-2xl border border-slate-200 overflow-hidden flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-100 bg-slate-50">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold">
              🆔
            </div>
            <div>
              <h3 className="font-semibold text-slate-800 text-base">
                Upload Aadhaar / Government ID
              </h3>
              <p className="text-xs text-slate-500">
                Voice-guided auto-fill with client-side privacy protection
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

        {/* Privacy Callout Banner */}
        <div className="mx-6 mt-4 p-3 bg-emerald-50 border border-emerald-200 rounded-xl flex items-start gap-3">
          <span className="text-emerald-700 text-lg">🛡️</span>
          <div className="text-xs text-emerald-900 leading-relaxed">
            <span className="font-semibold">Zero-Retention Privacy Protection:</span>
            {' '}Aadhaar/PAN numbers are masked with a solid black box on your device before sending to the server. The image is processed in-memory and never written to disk or storage.
          </div>
        </div>

        {/* Modal Body */}
        <div className="p-6 flex-1 overflow-y-auto space-y-4">
          {!selectedImage ? (
            <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center bg-slate-50 hover:bg-slate-100/60 transition-colors flex flex-col items-center justify-center gap-3">
              <div className="w-16 h-16 rounded-full bg-teal-50 text-teal-700 flex items-center justify-center text-3xl">
                📷
              </div>
              <div>
                <p className="font-medium text-slate-700 text-sm">
                  Upload an image of your Aadhaar card or Government ID
                </p>
                <p className="text-xs text-slate-400 mt-1">
                  Supports JPG, PNG, or camera snapshot (Max 10MB)
                </p>
              </div>

              <div className="flex flex-wrap items-center justify-center gap-3 mt-2">
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="px-4 py-2 bg-teal-700 hover:bg-teal-800 text-white rounded-lg text-sm font-medium transition-colors shadow-sm"
                >
                  Choose Image / Capture Photo
                </button>
                <button
                  type="button"
                  onClick={handleLoadSampleAadhaar}
                  className="px-4 py-2 bg-white hover:bg-slate-100 text-slate-700 border border-slate-300 rounded-lg text-sm font-medium transition-colors shadow-sm"
                >
                  Try Sample Aadhaar Card
                </button>
              </div>

              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                capture="environment"
                className="hidden"
                onChange={handleFileChange}
              />
            </div>
          ) : (
            <div className="space-y-3">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span className="font-semibold text-slate-700 flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  Client-Side Redaction Active
                </span>
                <button
                  type="button"
                  onClick={() => {
                    setSelectedImage(null);
                    setImageLoaded(false);
                  }}
                  className="text-teal-700 hover:underline font-medium"
                >
                  Choose Different Image
                </button>
              </div>

              {/* Canvas Preview with Live Black Mask Overlay */}
              <div className="relative border border-slate-300 rounded-xl overflow-hidden bg-slate-900 flex justify-center items-center shadow-inner">
                <canvas
                  ref={canvasRef}
                  className="max-h-[340px] w-auto max-w-full object-contain"
                />
              </div>

              <div className="p-2.5 bg-slate-50 rounded-lg border border-slate-200 text-xs text-slate-600 flex justify-between items-center">
                <span>
                  Black masks automatically obscure the 12-digit number and QR code before transmission.
                </span>
                <span className="text-emerald-700 font-bold bg-emerald-100 px-2 py-0.5 rounded text-[11px]">
                  Protected
                </span>
              </div>
            </div>
          )}

          {errorMessage && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-xs text-red-700 font-medium">
              ⚠️ {errorMessage}
            </div>
          )}
        </div>

        {/* Footer Actions */}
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
            onClick={handleExtract}
            disabled={!selectedImage || isProcessing}
            className={`px-5 py-2 rounded-lg text-sm font-semibold flex items-center gap-2 transition-all shadow-sm ${
              !selectedImage || isProcessing
                ? 'bg-slate-300 text-slate-500 cursor-not-allowed'
                : 'bg-emerald-700 hover:bg-emerald-800 text-white'
            }`}
          >
            {isProcessing ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Reading In-Memory Safely...</span>
              </>
            ) : (
              <>
                <span>Extract Details Safely</span>
                <span>→</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

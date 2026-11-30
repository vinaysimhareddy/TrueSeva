// API client for TrueSeva backend

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export async function sendChatMessage({
  transcript,
  currentState = 'INIT',
  collectedData = {},
  pendingValue = null,
  formType = null,
  language = null,
  appLanguage = 'en',
  sessionId = null,
  userId = null,
}) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat/turn`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        transcript,
        current_state: currentState,
        collected_data: collectedData,
        pending_value: pendingValue,
        form_type: formType,
        language,
        app_language: appLanguage,
        session_id: sessionId || 'session-1',
        user_id: userId || 'anonymous',
      }),
    });

    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.warn('API error:', error);
    throw error;
  }
}

/**
 * Creates a brand-new chat session in MongoDB Atlas for the user
 */
export async function createChatSession(userId = 'anonymous', title = 'New Chat') {
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat/session/new`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ user_id: userId, title }),
    });
    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.warn('createChatSession error:', error);
    return { session_id: `session_${Date.now()}`, user_id: userId, title };
  }
}

/**
 * Fetches previous chat sessions for a logged-in user from MongoDB Atlas
 */
export async function fetchChatHistory(userId) {
  if (!userId) return [];
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat/history/${userId}`);
    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }
    const data = await response.json();
    return data.sessions || [];
  } catch (error) {
    console.warn('fetchChatHistory error:', error);
    return [];
  }
}

/**
 * Fetches messages and details for a specific chat session
 */
export async function fetchChatSessionMessages(sessionId) {
  if (!sessionId) return { session: null, messages: [] };
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat/session/${sessionId}`);
    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.warn('fetchChatSessionMessages error:', error);
    return { session: null, messages: [] };
  }
}

export async function fetchApplications() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/applications`);
    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }
    const data = await response.json();
    return data.applications || [];
  } catch (error) {
    console.warn('Failed to fetch applications from server:', error);
    return [];
  }
}

/**
 * High-speed Speech-to-Text via Groq Whisper (`whisper-large-v3`) with Gemini fallback
 */
export async function transcribeAudio(audioBlob, filename = 'recording.webm') {
  try {
    const formData = new FormData();
    formData.append('audio_file', audioBlob, filename);

    const response = await fetch(`${API_BASE_URL}/api/transcribe`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Transcribe API returned ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.warn('transcribeAudio error:', error);
    throw error;
  }
}

/**
 * Unified Voice-Chat endpoint: records audio, transcribes with Groq Whisper, and executes conversation step
 */
export async function sendVoiceChat({
  audioBlob,
  filename = 'recording.webm',
  currentState = 'INIT',
  collectedData = {},
  pendingValue = null,
  formType = null,
  language = null,
  appLanguage = 'en',
  sessionId = null,
  userId = null,
}) {
  try {
    const formData = new FormData();
    formData.append('audio_file', audioBlob, filename);
    formData.append('current_state', currentState);
    formData.append('form_type', formType || '');
    formData.append('pending_value', pendingValue || '');
    formData.append('collected_data', JSON.stringify(collectedData || {}));
    if (language) {
      formData.append('language', language);
    }
    if (appLanguage) {
      formData.append('app_language', appLanguage);
    }
    if (sessionId) {
      formData.append('session_id', sessionId);
    }
    if (userId) {
      formData.append('user_id', userId);
    }

    const response = await fetch(`${API_BASE_URL}/api/voice-chat`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`VoiceChat API returned ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.warn('sendVoiceChat error:', error);
    throw error;
  }
}

/**
 * Synchronize authenticated Clerk user with MongoDB Atlas
 */
export async function syncUserWithBackend({
  clerkUserId,
  name,
  firstName,
  lastName,
  email,
  profileImage,
  preferredLanguage,
  createdAt,
}) {
  if (!clerkUserId) return null;

  try {
    const response = await fetch(`${API_BASE_URL}/api/users/sync`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        clerk_user_id: clerkUserId,
        name: name || '',
        first_name: firstName || '',
        last_name: lastName || '',
        email: email || '',
        profile_image: profileImage || '',
        preferred_language: preferredLanguage || 'en',
        created_at: createdAt || null,
      }),
    });

    if (!response.ok) {
      throw new Error(`User sync returned ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.warn('syncUserWithBackend error:', error);
    return null;
  }
}

/**
 * Create a Razorpay Order for Train Ticket Checkout
 * @param {number} amountPaise - Amount in paise (e.g. 50000 = ₹500, minimum 100 paise)
 * @param {string} currency - Currency code (default 'INR')
 * @param {string} receipt - Optional receipt ID
 * @param {object} notes - Optional metadata notes
 */
export async function createRazorpayOrder({ amountPaise, currency = 'INR', receipt, notes }) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/create-order`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        amount: amountPaise,
        currency,
        receipt,
        notes,
      }),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Failed to create Razorpay order: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error('[Razorpay] createRazorpayOrder error:', error);
    throw error;
  }
}

/**
 * Verify Razorpay HMAC-SHA256 Payment Signature and confirm ticket booking in MongoDB
 */
export async function verifyRazorpayPayment({
  razorpayOrderId,
  razorpayPaymentId,
  razorpaySignature,
  bookingDetails,
}) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/verify-payment`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        razorpay_order_id: razorpayOrderId,
        razorpay_payment_id: razorpayPaymentId,
        razorpay_signature: razorpaySignature,
        booking_details: bookingDetails,
      }),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Payment verification failed: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error('[Razorpay] verifyRazorpayPayment error:', error);
    throw error;
  }
}

/**
 * Privacy-First Document Extraction via Gemini Vision
 * Sends client-side masked canvas image bytes in-memory to backend
 */
export async function extractDocumentData({
  imageBlob,
  filename = 'masked_document.jpg',
  language = 'en',
  formType = null
}) {
  try {
    const formData = new FormData();
    formData.append('file', imageBlob, filename);
    formData.append('language', language || 'en');
    if (formType) {
      formData.append('form_type', formType);
    }

    const response = await fetch(`${API_BASE_URL}/api/extract-document`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Document extraction failed: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error('[Document OCR] extractDocumentData error:', error);
    throw error;
  }
}

/**
 * Confirms extracted citizen document data and persists to MongoDB Atlas
 */
export async function confirmDocumentData(docData) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/document/confirm`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(docData)
    });
    if (!response.ok) {
      throw new Error(`Failed to confirm document: ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.error('[Document OCR] confirmDocumentData error:', error);
    throw error;
  }
}

/**
 * Fetch Citizen Job Listings
 */
export async function fetchJobListings() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/listings`);
    if (!response.ok) throw new Error(`Server returned ${response.status}`);
    const data = await response.json();
    return data.jobs || [];
  } catch (err) {
    console.warn('fetchJobListings error:', err);
    return [];
  }
}

/**
 * In-Memory PDF Resume Parsing via Backend
 */
export async function parseResumePdf({ pdfBlob, filename = 'resume.pdf', language = 'en' }) {
  try {
    const formData = new FormData();
    formData.append('file', pdfBlob, filename);
    formData.append('language', language);

    const response = await fetch(`${API_BASE_URL}/api/resume/parse`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Resume parsing failed: ${response.status}`);
    }

    return await response.json();
  } catch (err) {
    console.error('parseResumePdf error:', err);
    throw err;
  }
}

/**
 * Submit Citizen Job Application to MongoDB Atlas
 */
export async function submitJobApplication(jobData) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/apply`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(jobData),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Application submission failed: ${response.status}`);
    }

    return await response.json();
  } catch (err) {
    console.error('submitJobApplication error:', err);
    throw err;
  }
}

/**
 * Fetch Submitted Job Applications from MongoDB Atlas
 */
export async function fetchJobApplications() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/applications`);
    if (!response.ok) throw new Error(`Server returned ${response.status}`);
    const data = await response.json();
    return data.applications || [];
  } catch (err) {
    console.warn('fetchJobApplications error:', err);
    return [];
  }
}




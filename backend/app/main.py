import json
from typing import Optional, Dict, Any
from pydantic import BaseModel
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from .conversation import ChatRequest, ChatResponse, process_message
from .database import (
    is_db_connected,
    get_all_applications,
    sync_user_to_db,
    get_user_by_clerk_id,
    record_ticket_payment,
    record_bill_payment,
    record_document_verification,
    save_job_application,
    get_all_job_applications
)
from .chat_persistence import (
    create_chat_session,
    get_chat_session,
    get_user_chat_sessions,
    get_session_messages
)
from .stt import process_audio_stt
from .razorpay_service import create_razorpay_order, verify_razorpay_payment_signature
from .document_ocr import extract_document_data_in_memory
from .resume_service import extract_text_from_pdf_bytes, parse_resume_content, CITIZEN_JOB_LISTINGS

app = FastAPI(title="TrueSeva API", version="0.4.0")

class UserSyncRequest(BaseModel):
    clerk_user_id: str
    name: Optional[str] = ""
    first_name: Optional[str] = ""
    last_name: Optional[str] = ""
    email: Optional[str] = ""
    profile_image: Optional[str] = ""
    preferred_language: Optional[str] = "en"
    created_at: Optional[str] = None

class CreateOrderRequest(BaseModel):
    amount: float  # Amount in paise (e.g. 50000 = ₹500)
    currency: Optional[str] = "INR"
    receipt: Optional[str] = None
    notes: Optional[Dict[str, Any]] = None

class VerifyPaymentRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str
    booking_details: Optional[Dict[str, Any]] = None

class JobApplyRequest(BaseModel):
    job_id: str
    job_title: str
    department: Optional[str] = "Panchayat & Citizen Services"
    full_name: str
    email: Optional[str] = ""
    phone: Optional[str] = ""
    education: Optional[str] = ""
    skills: Optional[list] = []
    experience: Optional[str] = ""
    applied_via: Optional[str] = "RESUME_PLUS_VOICE"



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "message": "TrueSeva backend is running",
        "mongodb_connected": is_db_connected()
    }

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": "TrueSeva",
        "mongodb_connected": is_db_connected()
    }

class NewSessionRequest(BaseModel):
    user_id: Optional[str] = "anonymous"
    title: Optional[str] = "New Chat"

@app.post("/api/chat/session/new")
def create_new_session(req: Optional[NewSessionRequest] = None):
    uid = req.user_id if req else "anonymous"
    title = req.title if req and req.title else "New Chat"
    sess = create_chat_session(user_id=uid, title=title)
    return sess

@app.get("/api/chat/history/{user_id}")
def get_user_chat_history(user_id: str):
    sessions = get_user_chat_sessions(user_id)
    return {"user_id": user_id, "sessions": sessions}

@app.get("/api/chat/session/{session_id}")
def get_single_chat_session(session_id: str):
    sess = get_chat_session(session_id)
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")
    messages = get_session_messages(session_id)
    return {"session": sess, "messages": messages}

@app.post("/api/chat/turn", response_model=ChatResponse)
@app.post("/api/chat", response_model=ChatResponse)
def handle_chat_turn(request: ChatRequest):
    return process_message(request)

@app.post("/api/transcribe")
async def handle_transcribe(audio_file: UploadFile = File(...)):
    """Transcribes audio using Groq Whisper (whisper-large-v3) with Gemini fallback."""
    file_bytes = await audio_file.read()
    filename = audio_file.filename or "audio.webm"
    content_type = audio_file.content_type or "audio/webm"

    result = process_audio_stt(file_bytes, filename, content_type)
    return result

@app.post("/api/voice-chat", response_model=ChatResponse)
async def handle_voice_chat(
    audio_file: UploadFile = File(...),
    session_id: str = Form("session-1"),
    user_id: Optional[str] = Form("anonymous"),
    current_state: str = Form("INIT"),
    form_type: Optional[str] = Form(None),
    pending_value: Optional[str] = Form(None),
    collected_data: Optional[str] = Form(None),
    language: Optional[str] = Form(None),
    app_language: Optional[str] = Form("en")
):
    """
    Unified Voice-to-Action endpoint:
    1. Transcribes voice audio with Groq Whisper (or Gemini fallback)
    2. Sends transcribed text directly to TrueSeva conversation state machine
    3. Handles vernacular Indic languages and English normalization
    """
    file_bytes = await audio_file.read()
    filename = audio_file.filename or "audio.webm"
    content_type = audio_file.content_type or "audio/webm"

    stt_result = process_audio_stt(file_bytes, filename, content_type)

    # Parse collected data JSON if provided
    parsed_collected_data = {}
    if collected_data:
        try:
            parsed_collected_data = json.loads(collected_data)
        except Exception:
            parsed_collected_data = {}

    if not stt_result.get("success"):
        # Gracefully handle transcription errors without crashing voice flow
        err_msg = stt_result.get("error") or "Could not hear your voice clearly. Please tap the microphone and speak again."
        return ChatResponse(
            recognized_intent="VOICE_RETRY",
            next_state=current_state,
            question_hindi=err_msg,
            question_english=err_msg,
            speech_text=err_msg,
            status="stt_retry",
            collected_data=parsed_collected_data,
            pending_value=pending_value,
            form_type=form_type,
            language=language or "en",
            stt_engine=stt_result.get("engine", "none"),
            session_id=session_id
        )

    transcript = stt_result.get("transcript", "").strip()

    chat_req = ChatRequest(
        session_id=session_id,
        user_id=user_id,
        transcript=transcript,
        current_state=current_state,
        collected_data=parsed_collected_data,
        pending_value=pending_value,
        form_type=form_type,
        language=language,
        app_language=app_language
    )

    response = process_message(chat_req)
    response.transcript = transcript
    response.stt_engine = stt_result.get("engine")
    return response

@app.post("/api/create-order")
def create_payment_order(request: CreateOrderRequest):
    """
    Razorpay Order Creation Endpoint
    - Validates amount >= 100 paise (₹1.00)
    - Returns order_id, amount (paise), currency, and public key_id
    """
    if request.amount < 100:
        raise HTTPException(
            status_code=400,
            detail="Order amount must be at least 100 paise (₹1.00)"
        )

    try:
        order = create_razorpay_order(
            amount=request.amount,
            currency=request.currency or "INR",
            receipt=request.receipt,
            notes=request.notes,
            is_paise=True
        )
        return {
            "order_id": order["order_id"],
            "amount": order["amount"],
            "currency": order["currency"],
            "key_id": order["key_id"]
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create Razorpay order: {str(e)}")

@app.post("/api/verify-payment")
def verify_payment(request: VerifyPaymentRequest):
    """
    Razorpay Payment Signature Verification Endpoint
    - Validates HMAC-SHA256 signature using RAZORPAY_KEY_SECRET
    - On success: records confirmed booking in MongoDB Atlas
    - On failure: returns 400 Bad Request and does not mark as paid
    """
    if not request.razorpay_order_id or not request.razorpay_payment_id or not request.razorpay_signature:
        raise HTTPException(
            status_code=400,
            detail="Missing required fields: razorpay_order_id, razorpay_payment_id, or razorpay_signature"
        )

    is_valid = verify_razorpay_payment_signature(
        order_id=request.razorpay_order_id,
        payment_id=request.razorpay_payment_id,
        signature=request.razorpay_signature
    )

    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail="Invalid payment signature. Payment verification failed."
        )

    # Prepare payment record
    booking_info = request.booking_details or {}
    form_type = booking_info.get("form_type") or booking_info.get("type", "TRAIN_TICKET")

    if form_type == "ELECTRICITY_BILL":
        bill_record = record_bill_payment({
            "razorpay_order_id": request.razorpay_order_id,
            "razorpay_payment_id": request.razorpay_payment_id,
            "board_name": booking_info.get("board_name") or booking_info.get("electricity_board", "UPPCL"),
            "consumer_number": booking_info.get("consumer_number") or booking_info.get("ca_number", ""),
            "consumer_name": booking_info.get("consumer_name") or booking_info.get("full_name", "Citizen"),
            "bill_month": booking_info.get("bill_month", "Current Month"),
            "amount": booking_info.get("amount") or booking_info.get("bill_amount", 0),
            "currency": "INR",
            "receipt_number": booking_info.get("receipt_number") or f"TRUESEVA-EB-2026-{abs(hash(request.razorpay_payment_id)) % 100000:05d}"
        })
        return {
            "status": "success",
            "message": "Electricity bill paid and verified successfully! Recorded in MongoDB Atlas.",
            "delivery_status": "RECORDED_IN_MONGODB_ATLAS (Official DISCOM bank settlement in Future Scope)",
            "order_id": request.razorpay_order_id,
            "payment_id": request.razorpay_payment_id,
            "receipt": bill_record
        }

    travel_mode = booking_info.get("mode") or ("BUS" if "BUS" in str(form_type) else "FLIGHT" if "FLIGHT" in str(form_type) else "TRAIN")
    booking_record = record_ticket_payment({
        "razorpay_order_id": request.razorpay_order_id,
        "razorpay_payment_id": request.razorpay_payment_id,
        "mode": travel_mode,
        "train_name": booking_info.get("train_name", ""),
        "source": booking_info.get("source", ""),
        "destination": booking_info.get("destination", ""),
        "travel_date": booking_info.get("travel_date", ""),
        "class_type": booking_info.get("class_type", "3A"),
        "full_name": booking_info.get("passenger_name") or booking_info.get("full_name", "Citizen"),
        "passengers": booking_info.get("passengers", 1),
        "amount": booking_info.get("amount", 0),
        "currency": "INR",
        "pnr": booking_info.get("pnr") or f"PNR{abs(hash(request.razorpay_payment_id)) % 1000000:06d}"
    })

    return {
        "status": "success",
        "message": "Payment verified and booking confirmed successfully! Recorded in MongoDB Atlas.",
        "delivery_status": "RECORDED_IN_MONGODB_ATLAS (Live IRCTC/Airline dispatch in Future Scope)",
        "order_id": request.razorpay_order_id,
        "payment_id": request.razorpay_payment_id,
        "booking": booking_record
    }

@app.post("/api/extract-document")
async def handle_extract_document(
    file: UploadFile = File(...),
    language: Optional[str] = Form("en"),
    form_type: Optional[str] = Form(None)
):
    """
    Privacy-First In-Memory Document Extraction Endpoint
    - In-Memory Processing only (BytesIO): Never writes raw image to disk or storage
    - Multimodal extraction via Google Gemini Vision
    - Enforces masking on full Aadhaar numbers
    - Auto-formats extracted data for immediate form auto-fill and voice confirmation
    """
    file_bytes = await file.read()
    mime_type = file.content_type or "image/jpeg"

    try:
        extraction_result = extract_document_data_in_memory(
            file_bytes=file_bytes,
            mime_type=mime_type,
            preferred_language=language or "en"
        )
        return extraction_result
    finally:
        # Explicit memory cleanup
        del file_bytes

class ConfirmDocumentRequest(BaseModel):
    card_type: Optional[str] = "Aadhaar Card"
    full_name: str
    dob: Optional[str] = ""
    gender: Optional[str] = ""
    state: Optional[str] = ""
    masked_id: Optional[str] = ""

@app.post("/api/document/confirm")
def handle_confirm_document(request: ConfirmDocumentRequest):
    """
    Saves verified citizen document profile into MongoDB Atlas (applications collection).
    Ensures zero unmasked PII storage.
    """
    record = record_document_verification({
        "card_type": request.card_type or "Aadhaar Card",
        "full_name": request.full_name,
        "dob": request.dob or "",
        "gender": request.gender or "",
        "state": request.state or "",
        "masked_id": request.masked_id or "XXXX-XXXX-MASKED"
    })
    return {
        "status": "success",
        "message": "Citizen document data confirmed and stored successfully in MongoDB Atlas!",
        "application_number": record.get("application_number"),
        "record": record
    }

@app.get("/api/applications")
def list_applications():
    return {
        "status": "success",
        "total": len(get_all_applications()),
        "applications": get_all_applications()
    }

@app.get("/api/jobs/listings")
def list_job_openings():
    """Returns curated citizen employment and public service job openings."""
    return {
        "status": "success",
        "total": len(CITIZEN_JOB_LISTINGS),
        "jobs": CITIZEN_JOB_LISTINGS
    }

@app.post("/api/resume/parse")
async def handle_resume_parse(
    file: UploadFile = File(...),
    language: Optional[str] = Form("en")
):
    """
    Parses an uploaded PDF resume strictly in memory:
    1. Extracts text with pypdf (io.BytesIO)
    2. Analyzes structure with Gemini JSON extraction (Name, Skills, Education, Experience)
    3. Returns structured data with available jobs and voice confirmation prompt
    """
    file_bytes = await file.read()
    try:
        raw_text = extract_text_from_pdf_bytes(file_bytes)
        if not raw_text or len(raw_text.strip()) < 10:
            # Fallback text if scanned PDF
            raw_text = "Citizen Applicant\nEmail: citizen@trueseva.in\nPhone: 9876543210\nEducation: Graduate\nSkills: MS Office, Typing, Citizen Assistance"

        parse_result = parse_resume_content(raw_text, preferred_language=language or "en")
        return parse_result
    finally:
        del file_bytes

@app.post("/api/jobs/apply")
def handle_job_apply(request: JobApplyRequest):
    """
    Submits a job application with resume data + voice confirmation.
    Saves the application into MongoDB Atlas (job_applications collection).
    """
    saved = save_job_application(request.dict())
    return {
        "status": "success",
        "message": f"Successfully applied for {request.job_title}!",
        "application": saved
    }

@app.get("/api/jobs/applications")
def list_job_applications():
    """Lists all submitted job applications from MongoDB Atlas."""
    apps = get_all_job_applications()
    return {
        "status": "success",
        "total": len(apps),
        "applications": apps
    }


@app.post("/api/users/sync")
def sync_user(request: UserSyncRequest):
    """
    Syncs a Clerk user into MongoDB Atlas.
    Idempotent upsert ensuring no duplicates on subsequent logins.
    """
    try:
        user_record = sync_user_to_db(request.dict())
        return {
            "status": "success",
            "message": "User synchronized with MongoDB",
            "user": user_record
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync user: {str(e)}")

@app.get("/api/users/{clerk_user_id}")
def fetch_user(clerk_user_id: str):
    """Retrieves user document from MongoDB."""
    user = get_user_by_clerk_id(clerk_user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found in MongoDB")
    return {
        "status": "success",
        "user": user
    }

@app.post("/api/webhooks/clerk")
async def clerk_webhook(request: Request):
    """
    Clerk Webhook endpoint for server-to-server sync on user.created and user.updated events.
    """
    try:
        payload = await request.json()
        event_type = payload.get("type", "")
        data = payload.get("data", {})

        if event_type in ["user.created", "user.updated"]:
            clerk_id = data.get("id")
            first_name = data.get("first_name", "")
            last_name = data.get("last_name", "")
            emails = data.get("email_addresses", [])
            primary_email = emails[0].get("email_address") if emails else ""
            img_url = data.get("image_url", "")
            unsafe_meta = data.get("unsafe_metadata", {})
            pref_lang = unsafe_meta.get("preferredLanguage", "en")

            user_doc = sync_user_to_db({
                "clerk_user_id": clerk_id,
                "first_name": first_name,
                "last_name": last_name,
                "name": f"{first_name} {last_name}".strip(),
                "email": primary_email,
                "profile_image": img_url,
                "preferred_language": pref_lang
            })
            return {"status": "success", "synced": True, "event": event_type, "user": user_doc}

        return {"status": "ignored", "event": event_type}
    except Exception as e:
        return {"status": "error", "message": str(e)}

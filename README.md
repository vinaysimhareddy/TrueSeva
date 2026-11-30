# TrueSeva — Voice-First Citizen Digital Public Infrastructure

> **Democratizing Digital Services for Citizens through Voice, RAG, and AI**  
> Book travel tickets, pay utility bills, and auto-fill public forms simply by speaking.

---

> [!IMPORTANT]
> **HACKATHON DEMO & PROOF OF CONCEPT (PoC) NOTICE**  
> **TrueSeva is an experimental hackathon demonstration and proof-of-concept prototype.**  
> It showcases conversational voice interactions, multilingual speech processing, conversation RAG grounding, automated slot-filling, and multimodal in-memory document extraction. **It is NOT connected to live production government portals, live IRCTC railway booking systems, state electricity DISCOM payment gateways, or live banking switches.** All real-time production integrations, official certifications, and payment settlements are classified under **Future Scope**.

---

## 📌 Problem Statement: The Digital Divide

Over **800+ million citizens** in rural, semi-urban, and non-English-speaking regions face steep barriers when accessing essential digital public infrastructure and utility services:

1. **Language and Literacy Barrier**:
   - Most government, utility, and ticketing portals are designed primarily in formal, bureaucratic language with complex interfaces.
   - Dense multi-field forms, confusing dropdown menus, and technical terminology alienate semi-literate, non-technical, or elderly citizens.

2. **The Cyber Cafe and Intermediary Trap**:
   - To book a train ticket, pay an electricity bill, or submit an application, rural citizens frequently travel 10 to 20 kilometers to the nearest cyber cafe or service kiosk.
   - Intermediaries often charge unofficial convenience fees (ranging from 50 to 250 Rupees per transaction), and manual data-entry errors frequently cause application rejections.

3. **Complex, Fragmented Platforms**:
   - Citizens must navigate separate apps and websites for railway bookings, state transport buses, electricity boards, and examination registrations.
   - Typing on small mobile keyboards is frustrating, error-prone, and exclusionary for users unfamiliar with standard smartphone input methods.

---

## 💡 What We Are Solving (Our Vision)

**TrueSeva** bridges this digital divide with an **accessible, voice-first conversational assistant** that enables citizens to access digital services simply by **speaking in their native language**.

- **Speak Naturally Without Typing**: Citizens can speak naturally in their preferred spoken tongue (such as Hindi, Telugu, Tamil, Marathi, Bengali, or English). TrueSeva recognizes user intent, extracts required information step-by-step, and completes the flow.
- **Continuous Call-Style Voice Experience**: Modeled after a natural phone call with continuous listening, barge-in interruption (users can speak while the AI is responding), and automatic voice audio playback.
- **Dual-Language Architecture**:
  - **Spoken Voice**: Generates spoken audio responses in the exact language the user spoke.
  - **Screen Text**: Displays clean, structured confirmations and cards in the user's selected application interface language.
- **Conversation RAG (Retrieval-Augmented Generation)**: Grounded conversation memory across turns and sessions that prevents the context-reset bug when users ask follow-up questions about timings or fares.
- **Mandatory Payment Gate (Zero Fake Completion)**: No ticket or bill payment is marked confirmed without authentic Razorpay order creation and signature verification.
- **Privacy-First In-Memory Document Auto-Fill**: Users can attach an image or PDF of an identity card or utility bill; details are parsed entirely in RAM (`io.BytesIO`) without ever writing sensitive citizen files to server storage, with automatic Aadhaar number masking (`XXXX-XXXX-1234`).

---

## 🏗️ System Architecture & AI Pipeline

TrueSeva uses a dual-engine architecture to deliver responsive real-time voice and contextual reasoning:

```
                      ┌─────────────────────────────────────────┐
                      │             Citizen / User              │
                      │  (Voice Speech / Text / Document Photo) │
                      └────────────────────┬────────────────────┘
                                           │
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │          React 19 + Vite Frontend       │
                      │  • Top Sticky Call-Style Voice Bar      │
                      │  • Dual-Language UI Display Engine      │
                      │  • Razorpay Standard Web Checkout       │
                      │  • Attachment (+) Popover Menu          │
                      └────────────────────┬────────────────────┘
                                           │  REST / Audio Streams
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │           FastAPI Backend               │
                      │  • Stateless In-Memory Audio Processing │
                      │  • Conversation RAG Grounding Engine    │
                      │  • HMAC-SHA256 Razorpay Verification    │
                      └─────────────┬───────────────────────────┘
                                    │
           ┌────────────────────────┴────────────────────────┬──────────────────────────────────┐
           ▼                                                 ▼                                  ▼
┌─────────────────────────────────┐        ┌──────────────────────────────────┐   ┌───────────────────────────┐
│          Groq Engine            │        │         Gemini Pro API           │   │      MongoDB Atlas        │
│  • Speech-to-Text Transcription │        │  • Intent Recognition & Slots    │   │      (trueseva_db)        │
│  • Spoken Language Detection    │        │  • Context-Grounded Turn RAG     │   │ • chat_sessions (state)   │
│  • Low-Latency Spoken TTS       │        │  • Ticket & Bill Flow Guidance   │   │ • chat_messages (turns)   │
└─────────────────────────────────┘        │  • In-Memory Multimodal Vision   │   │ • applications (bookings) │
                                           └──────────────────────────────────┘   └───────────────────────────┘
```

---

## 🎯 Current Working Prototype Scope (Demo PoC)

The current hackathon version showcases **three core conversational flows**:

### 1. 🎫 Ticket Booking Voice Assistant (Bus, Train, Flight)
- Intent-driven journey: asks what the user wants to do, confirms mode, origin, destination, date, and passengers.
- Runs live candidate travel search and presents candidate trains, timings, and fares.
- Grounded follow-ups: citizens can ask *"tell me both train timings"* or *"which one is earlier?"* without losing search context.
- **Mandatory Payment Gate**: When the citizen confirms, status transitions to `ready_to_pay` (`PENDING_PAYMENT`). It opens Razorpay Checkout and assigns a confirmed PNR only after HMAC signature verification.

### 2. ⚡ Electricity Bill Payment
- Guides the citizen through selecting their state electricity board and entering their Consumer ID.
- Fetches and parses bill details, providing verbal confirmation of consumer name, billing cycle, and amount due.
- Initiates checkout for the exact bill amount and issues an official receipt number (`EB-XXXXX`) saved in MongoDB Atlas.

### 3. 📄 Document & Photo Auto-Fill (Attachment Menu)
- Attachment popover menu allowing citizens to take a photo via camera, select an image, or upload a document/PDF.
- In-memory OCR and multimodal extraction via Gemini Vision to auto-extract full verbatim text and structured fields: Name, Date of Birth, Gender, State, District, Address, Masked ID, Consumer Number, and Bill Amount.
- **Aadhaar Redaction**: Automatically masks all 12-digit numbers to `XXXX-XXXX-1234` before displaying or storing.
- Zero disk storage (`io.BytesIO`) for maximum citizen privacy.

---

## 🧠 Conversation RAG & Persistence Architecture

### The Context-Reset Problem & The Solution
In standard slot-filling bots, when candidate travel options are presented and the user asks a follow-up question (such as *"tell me both train timings"* or *"what is the fare?"*), the state machine resets and asks for origin and destination again.

TrueSeva solves this with **Turn-by-Turn RAG Grounding**:
1. **Immediate Ingestion**: Incoming user utterances are saved immediately to `chat_messages` in MongoDB Atlas.
2. **Context Assembly**: `retrieve_user_context_rag()` loads:
   - The active session's recent message history (last 15 turns).
   - Current active slots and `offered_options` (candidate trains, timings, fares).
   - Past conversation turns and verified bookings across sessions for the same user.
3. **Prompt Grounding**: Injects `[Current Session & Active State]` and `[Retrieved Past Context]` into Gemini Pro.
4. **Follow-Up Answering**: Follow-ups are answered directly from context without resetting the booking flow.

### MongoDB Collections (`trueseva_db`)
- `chat_sessions`: Tracks `session_id`, `user_id`, `active_flow`, `active_state`, `context_slots`, `offered_options`, and timestamps.
- `chat_messages`: Stores `session_id`, `user_id`, `role`, `display_text`, `spoken_text`, `detected_language`, `metadata`, and timestamps.
- `applications`: Persists verified bookings and bill payment receipts with payment IDs, PNRs, and delivery statuses.

---

## 💳 Real Razorpay Payment Gate (Zero Fake Completion)

- **Elimination of Fake Submissions**: No booking or bill settlement is marked `CONFIRMED` or `PAID` without verified payment.
- **Two-Step Order Lifecycle**:
  1. `POST /api/create-order`: Generates a real Razorpay order ID for the exact fare/bill amount in paise.
  2. `POST /api/verify-payment`: Verifies the cryptographic HMAC-SHA256 signature using `RAZORPAY_KEY_SECRET`.
- **Honest Delivery Status**: Clearly records that live IRCTC railway ticket and WhatsApp dispatch is classified under Future Scope (PoC demo mode), never falsely claiming an external e-ticket was sent.
- **Failure Recovery**: If payment is cancelled (`modal.ondismiss`) or fails, status remains `PENDING_PAYMENT` with an immediate retry button.

---

## 🔮 Future Scope (Roadmap for Real-World Deployment)

Because TrueSeva is currently an early-stage prototype, all production integrations and enterprise scaling features are planned for future phases:

| Domain | Planned Real-World Implementation |
|---|---|
| **Live Railway / IRCTC Integration** | Official partnership integration with CRIS / IRCTC APIs for live train seat inventory, real PNR generation, and automated ticket confirmation. |
| **State Bus & Airline APIs** | Direct integrations with the open mobility network (ONDC), state road transport corporations, and global flight distribution systems (GDS). |
| **Bharat BillPay (BBPS)** | Certified NPCI Bharat Bill Payment System switch integration for real-time bill fetching and instant receipt generation across utility billers nationwide. |
| **Government Certificate Issuance** | Direct API linkage with State e-District administration portals and DigiLocker to submit verified applications for citizen certificates. |
| **Voice-Authenticated UPI Payments** | Integration with NPCI voice payment standards (such as UPI 123PAY) for secure, voice-authorized payment debits without smartphone app switching. |
| **Offline Voice AI (Edge Models)** | Quantized on-device speech-to-text and text-to-speech models to support rural users in areas with low or intermittent internet connectivity. |
| **All Scheduled Languages** | Broadening speech recognition and synthesis pipelines to support all officially recognized regional languages and spoken dialects. |
| **Public Kiosk Terminals** | Adapting the TrueSeva software for low-cost hardware terminals deployed at village council offices and post offices. |

---

## 🛠️ Tech Stack

- **Frontend**: React 19, Vite, Tailwind CSS, Lucide React, Web Speech API, Web Audio API, Razorpay Checkout SDK
- **Backend**: FastAPI, Uvicorn, Python 3.12+, Pydantic, PyPDF, Pillow, HTTPX
- **Database**: MongoDB Atlas (`trueseva_db`)
- **AI & Speech Providers**:
  - **Groq API**: High-speed speech-to-text transcription (`whisper-large-v3`) and spoken vernacular voice synthesis
  - **Google Gemini API**: Gemini 2.5 Pro / Flash for structured reasoning, conversation RAG, and in-memory multimodal document extraction
- **Payments**: Razorpay Standard Web Checkout with HMAC-SHA256 backend signature verification
- **Deployment**: Docker, Docker Compose, Render (Backend Web Service), Vercel (Frontend SPA)

---

## 🚀 Cloud Deployment Guide

### 1. Deploy Backend to Render (`render.com`)
1. Create a **New Web Service** connected to your repository on [Render](https://dashboard.render.com).
2. Configure settings:
   - **Name:** `trueseva-backend`
   - **Root Directory:** `backend`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Add Environment Variables:
   - `PYTHON_VERSION`: `3.12.0`
   - `DATABASE_NAME`: `trueseva_db`
   - `MONGODB_URI`: Your MongoDB Atlas URI
   - `GEMINI_API_KEY`: Your Gemini API Key
   - `GROQ_API_KEY`: Your Groq API Key
   - `RAZORPAY_KEY_ID`: Your Razorpay Key ID
   - `RAZORPAY_KEY_SECRET`: Your Razorpay Key Secret
4. Deploy and copy your Render URL (e.g., `https://trueseva-backend.onrender.com`).
5. Verify health: `https://trueseva-backend.onrender.com/health`.

### 2. Deploy Frontend to Vercel (`vercel.com`)
1. Import your repository on [Vercel](https://vercel.com/new).
2. Configure settings:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
3. Add Environment Variables:
   - `VITE_API_BASE_URL`: Your Render backend URL (e.g. `https://trueseva-backend.onrender.com` — *no trailing slash*)
   - `VITE_CLERK_PUBLISHABLE_KEY`: Your Clerk publishable key (`pk_test_...`)
   - `VITE_RAZORPAY_KEY_ID`: Your Razorpay Key ID (`rzp_test_...`)
4. Click **Deploy**. Vercel will build the frontend using `frontend/vercel.json` rewrite routing.

---

## 💻 Local Getting Started

### Option A: One-Command Docker Setup (Zero Keys / Keyless Sandbox Mode)

You can launch TrueSeva immediately using Docker Compose without needing any API keys. The application automatically starts in keyless demonstration mode:

```bash
# Clone the repository
git clone https://github.com/vinaysimhareddy/TrueSeva.git
cd TrueSeva

# Run directly with Docker Compose (No .env file or API keys required)
docker compose up --build
```
- Frontend: `http://localhost:5173`
- Backend API & Health Check: `http://localhost:8000/health`
- Interactive Swagger Docs: `http://localhost:8000/docs`

---

### Option B: Local Development Setup

#### Prerequisites
- Node.js (v18+)
- Python (v3.10+)

#### 1. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment (Windows PowerShell)
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Copy .env.example to .env and configure your keys
# If omitted or left with placeholders, TrueSeva runs seamlessly in sandbox mode
cp ../.env.example .env

# Run FastAPI server (from backend directory)
uvicorn app.main:app --reload --port 8000
```
- API Health Check: `http://localhost:8000/health`
- Swagger Documentation: `http://localhost:8000/docs`

#### 2. Frontend Setup
Open a separate terminal:
```bash
# Navigate to frontend directory
cd frontend

# Install node dependencies
npm install

# Start Vite dev server
npm run dev
```
- Open `http://localhost:5173` in **Google Chrome** (recommended for Web Speech and Web Audio API support).

---

## 👥 Target Users & Impact

- **Elderly Citizens**: Who struggle with small fonts, touch screens, and complex multi-step mobile apps.
- **Rural Workers & Farmers**: Who are comfortable expressing their requests verbally in their mother tongue rather than typing.
- **Migrant Workers**: Who need fast, transparent travel bookings and bill payments without paying third-party agent markups.
- **First-Time Internet Users**: Providing digital dignity by making public services as accessible as a phone call.

---

## ⚖️ Disclaimer

This repository is an academic and hackathon prototype developed solely for demonstration purposes. Product names, agency logos, and trademarks (such as IRCTC, Aadhaar, DigiLocker, Razorpay) are referenced strictly for conceptual illustration of public user journeys.

# 🇮🇳 TrueSeva — Voice-First Citizen Digital Public Infrastructure

> **Democratizing Digital Services for Citizens through Voice and AI**  
> Book tickets, pay utility bills, and access digital public services simply by speaking.

---

> [!IMPORTANT]
> **HACKATHON DEMO & PROOF OF CONCEPT (PoC) NOTICE**  
> **TrueSeva is an experimental hackathon demonstration and proof-of-concept prototype.**  
> It showcases conversational voice interactions, multilingual speech processing, automated slot-filling, and multimodal document extraction. **It is NOT connected to live production government portals, live IRCTC railway booking systems, state electricity DISCOM payment gateways, or live banking switches.** All real-time production integrations, official certifications, and payment settlements are classified under **Future Scope**.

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
- **Privacy-First In-Memory Document Auto-Fill**: Users can attach an image or PDF of an identity card or utility bill using an attachment menu; details are parsed entirely in memory without ever writing sensitive citizen files to server storage.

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
                      │  • Attachment (+) Popover Menu          │
                      └────────────────────┬────────────────────┘
                                           │  REST / Audio Streams
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │           FastAPI Backend               │
                      └─────────────┬───────────────────────────┘
                                    │
           ┌────────────────────────┴────────────────────────┐
           ▼                                                 ▼
┌─────────────────────────────────┐        ┌──────────────────────────────────┐
│          Groq Engine            │        │         Gemini Pro API           │
│  • Speech-to-Text Transcription │        │  • Intent Recognition & Slots    │
│  • Spoken Language Detection    │        │  • Ticket & Bill Flow Guidance   │
│  • Fast Voice Audio Synthesis   │        │  • In-Memory Multimodal Vision   │
└─────────────────────────────────┘        └──────────────────────────────────┘
```

---

## 🎯 Current Working Prototype Scope (Demo PoC)

The current hackathon version showcases **three core conversational flows**:

### 1. 🎫 Ticket Booking Voice Assistant (Demo Flow)
- Conversational journey for booking **Bus, Train, or Flight**.
- Collects departure station, destination, date of travel, and passenger count step-by-step.
- Formulates structured travel queries and displays confirmation summaries.
- *Status*: Conversational flow and slot-tracking prototype.

### 2. ⚡ Electricity Bill Payment (Demo Flow)
- Guides the citizen through selecting their state electricity board and entering their Consumer ID.
- Fetches and parses bill amounts, providing verbal confirmation.
- Includes a sandbox checkout confirmation flow to demonstrate frictionless bill settlement.
- *Status*: Conversational inquiry and sandbox checkout demo.

### 3. 📄 Document & Photo Auto-Fill (Attachment Menu)
- Attachment menu allowing users to take a photo, select an image, or upload a document/PDF.
- In-memory OCR and multimodal extraction via Gemini Vision to auto-extract Name, Date of Birth, ID Number, or Bill details.
- Zero disk storage (`io.BytesIO`) for maximum citizen privacy.
- *Status*: Functional in-memory extraction demo.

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

- **Frontend**: React 19, Vite, Tailwind CSS, Lucide React, Web Speech API, Web Audio API
- **Backend**: FastAPI, Uvicorn, Python 3.12+, Pydantic
- **AI & Speech Providers**:
  - **Groq API**: High-speed speech-to-text transcription and low-latency voice responses
  - **Google Gemini API**: Gemini 2.5 Flash / Pro for multimodal document understanding and structured slot tracking
- **Storage & Privacy**: In-memory byte streaming (`io.BytesIO`) with zero temporary file writes to disk

---

## 🚀 Getting Started

### Option A: One-Command Docker Setup (Zero Keys / Keyless Sandbox Mode)

You can launch TrueSeva immediately using Docker Compose without needing any API keys. The application automatically starts in a keyless demonstration mode:

```bash
# Clone the repository
git clone https://github.com/your-username/TrueSeva.git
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
- (Optional) API Keys for live external integrations:
  - `GROQ_API_KEY` (Groq speech transcription & voice)
  - `GEMINI_API_KEY` (Google Gemini Pro reasoning & multimodal vision)
  - `MONGODB_URI` (MongoDB Atlas chat persistence)
  - `RAZORPAY_KEY_ID` & `RAZORPAY_KEY_SECRET` (Razorpay payment gateway)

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

# Or from project root:
# uvicorn backend.app.main:app --reload --port 8000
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

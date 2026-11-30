# 🇮🇳 TrueSeva (ट्रू सेवा) — Voice-First Citizen Digital Public Infrastructure

> **Democratizing Digital Services for Bharat through Voice & AI**  
> बोलकर टिकट बुक करें, बिल भरें और सरकारी सेवाओं का लाभ उठाएं।

---

> [!IMPORTANT]
> **HACKATHON DEMO & PROOF OF CONCEPT (PoC) NOTICE**  
> **TrueSeva is currently an experimental hackathon demonstration and proof-of-concept prototype.**  
> It showcases conversational voice interactions, multilingual speech synthesis, AI slot-filling, and multimodal document extraction. **It is NOT connected to live production government mainframes, live IRCTC ticket reservation engines, state DISCOM billing gateways, or live banking production switches.** All real-time production integrations, official certifications, and payment settlements are classified under **Future Scope**.

---

## 📌 Problem Statement: The Digital Divide in Bharat

Over **800+ million citizens** in rural, semi-urban, and non-English-speaking regions of India face steep barriers when accessing essential digital public infrastructure and utility services:

1. **Language & Literacy Barrier**:
   - Most government, utility, and ticketing portals are designed primarily in formal, bureaucratic English or rigid standard regional scripts.
   - Complex multi-field forms, confusing dropdowns, and technical jargon alienate semi-literate or elderly citizens.

2. **The Cyber Café & Intermediary Trap**:
   - To book a basic train ticket, pay an electricity bill, or apply for a certificate, rural citizens frequently travel 10–20 kilometers to the nearest cyber café or CSC center.
   - Intermediaries often charge steep unofficial fees (₹50 to ₹250 per transaction/form) and manual typing errors can lead to rejected applications.

3. **Complex, Fragmented Portals**:
   - Citizens must navigate separate apps and websites for train tickets (IRCTC), state transport buses, electricity boards (state DISCOMs), and exam registrations.
   - Typing on small mobile keyboards is frustrating, error-prone, and exclusionary for users unfamiliar with standard digital interfaces.

---

## 💡 What We Are Solving (Our Vision)

**TrueSeva** bridges this digital divide with a **voice-first, multimodal conversational assistant** that allows any citizen to access digital services simply by **talking in their mother tongue**.

- **Speak Naturally, No Typing Needed**: Citizens speak casually in their everyday vernacular (**Hindi, Hinglish, Telugu, Tamil, Marathi, Bengali, or English**). TrueSeva understands intent, extracts key details, and handles the flow.
- **Continuous Call-Style Voice**: Modeled like a phone call with continuous listening, barge-in interruption (users can speak while AI talks), and auto-play vernacular responses.
- **Dual-Language Architecture**:
  - **Spoken Voice**: Answers aloud in the exact dialect/language the user spoke.
  - **Screen Text**: Displays clear, structured confirmations in the user's chosen UI language.
- **Privacy-First In-Memory Document Auto-Fill**: Users can attach an image or PDF of an ID or bill through a clean attachment menu; fields are extracted in-memory (`io.BytesIO`) without ever saving sensitive documents to disk.

---

## 🏗️ System Architecture & AI Split

TrueSeva uses a dual-engine architecture to ensure responsive real-time voice and deep reasoning:

```
                      ┌─────────────────────────────────────────┐
                      │             Citizen / User              │
                      │  (Voice Speech / Text / Document Photo) │
                      └────────────────────┬────────────────────┘
                                           │
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │          React 19 + Vite Frontend       │
                      │  • Top Sticky Call-Style Voice Controls │
                      │  • Dual-Language UI Display Engine      │
                      │  • ChatGPT-Style Attachment (+) Menu    │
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
│  • Voice-to-Text (STT Whisper)  │        │  • Intent Recognition & Slots    │
│  • Spoken Dialect Detection     │        │  • Ticket & Bill Flow Guidance   │
│  • Fast Vernacular Voice Audio  │        │  • In-Memory Multimodal Vision   │
└─────────────────────────────────┘        └──────────────────────────────────┘
```

---

## 🎯 Current Working Prototype Scope (Demo PoC)

The current hackathon version showcases **three core conversational flows**:

### 1. 🎫 Ticket Booking Voice Assistant (Demo Flow)
- Conversational journey for booking **Bus, Train, or Flight**.
- Collects departure, destination, date of travel, and passenger count step-by-step.
- Formulates structured search queries and displays confirmation summaries.
- *Status*: Conversational flow & slot-tracking prototype.

### 2. ⚡ Electricity Bill Payment (Demo Flow)
- Guides the user through selecting their state/DISCOM board and providing their Consumer ID.
- Parses bill amount and provides voice verification.
- Integrated with sandbox checkout confirmation to illustrate frictionless bill settlement.
- *Status*: Conversational inquiry & mock checkout demo.

### 3. 📄 Document & Photo Auto-Fill (ChatGPT-Style Attachment)
- Built-in `+` menu allowing users to take a photo, upload an image, or upload a document/PDF.
- In-memory OCR and multimodal extraction via Gemini Vision to auto-extract Name, Date of Birth, ID Number, or Bill details.
- Zero disk storage (`io.BytesIO`) for data privacy.
- *Status*: Fully functional in-memory extraction demo.

---

## 🔮 Future Scope (Roadmap for Real-World Deployment)

Because this is currently a proof-of-concept demo, all live enterprise integrations and production scaling features are planned for future development:

| Domain | Planned Real-World Implementation |
|---|---|
| **Live Railway / IRCTC Integration** | Official partnership integration with CRIS / IRCTC APIs for live seat inventory, real PNR generation, and automated Tatkal bookings. |
| **State Bus & Airline APIs** | Direct tie-ins with ONDC Network, state transport corporations (MSRTC, TSRTC, APSRTC, UPSRTC), and global flight distribution systems (GDS). |
| **Bharat BillPay (BBPS)** | Certified NPCI Bharat Bill Payment System (BBPS) switch integration for real-time bill fetching and instant receipt generation across 20,000+ utility billers. |
| **Government Certificate Issuance** | Direct API linkage with State e-District portals and DigiLocker to submit verified applications for Income, Caste, and Domicile certificates. |
| **Voice-Authenticated UPI Payments** | Integration with NPCI's **UPI 123PAY** and sound-based payment tokens for seamless, biometric/voice-authorized debiting without smartphone app hopping. |
| **Offline Voice AI (Edge Models)** | Edge-quantized on-device STT and TTS models to support users in remote rural areas with intermittent 2G/3G internet connectivity. |
| **22 Scheduled Indian Languages** | Expansion of speech recognition and synthesis pipelines to cover all 22 Eighth Schedule Indian languages and local regional dialects. |
| **Accessible Hardware Terminals** | Deployment of TrueSeva software onto low-cost kiosk hardware at Panchayat offices and post offices. |

---

## 🛠️ Tech Stack

- **Frontend**: React 19, Vite, Tailwind CSS, Lucide React, Web Speech API, Web Audio API
- **Backend**: FastAPI, Uvicorn, Python 3.12+, Pydantic
- **AI & Speech Providers**:
  - **Groq API**: High-speed speech-to-text (Whisper-large-v3) & low-latency conversational responses
  - **Google Gemini API**: Gemini 2.5 Flash / Pro for multimodal document understanding and structured slot tracking
- **Storage & Privacy**: In-memory byte streaming (`io.BytesIO`) with zero temporary file writes to disk

---

## 🚀 Getting Started Locally

### Prerequisites
- Node.js (v18+)
- Python (v3.10+)
- API Keys:
  - `GROQ_API_KEY` (from [Groq Console](https://console.groq.com/))
  - `GEMINI_API_KEY` (from [Google AI Studio](https://aistudio.google.com/))

### 1. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment (Windows PowerShell)
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
# Copy .env.example to .env and fill in your API keys
cp .env.example .env

# Run FastAPI server
uvicorn backend.app.main:app --reload --port 8000
```
- API Health Check: `http://localhost:8000/health`
- Swagger Documentation: `http://localhost:8000/docs`

### 2. Frontend Setup
Open a separate terminal:
```bash
# Navigate to frontend directory
cd frontend

# Install node dependencies
npm install

# Start Vite dev server
npm run dev
```
- Open `http://localhost:5173` in **Google Chrome** (recommended for full microphone and speech synthesis support).

---

## 👥 Target Users & Impact

- **Elderly Citizens**: Who struggle with small fonts, touch screens, and complex authentication flows.
- **Rural Artisans & Farmers**: Who are comfortable expressing their requirements orally in vernacular dialects.
- **Migrant Workers**: Who need fast, honest travel ticketing and bill settlements without paying extortionate agent commissions.
- **First-Time Internet Users**: Introducing digital dignity by making public services as accessible as a phone conversation.

---

## ⚖️ Disclaimer

This repository is an academic/hackathon prototype developed for demonstration purposes. Product names, agency logos, and trademarks (e.g., IRCTC, Aadhaar, DigiLocker, Razorpay) are used strictly for conceptual illustration of public user journeys.

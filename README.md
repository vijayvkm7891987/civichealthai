# CivicHealth AI v3 — Gemini Live Voice, ABDM Guardrails & Connected Care Platform

Upgraded dual-agent public health platform designed for **clinic queue reduction**, **interruptible vernacular voice**, **ABDM-compliant safety guardrails**, and **end-to-end care navigation**.

## What's New in v3
1. **Gemini Live API (`gemini-3.8-live`) Real-Time Vernacular Voice:**
   - Dedicated WebSocket bridge (`/ws/live`) streaming 16kHz PCM audio in and 24kHz PCM audio out.
   - Supports **barge-in / interruption** (`interrupted` event) and multi-language vernacular switching (English, Hindi, Gujarati, Marathi, Tamil, Telugu, Bengali).
2. **Strict Clinic & ABDM Safety Guardrails (`backend/guardrails.py`):**
   - Deterministic red-flag interceptor (chest pain, breathing difficulty, unconsciousness, severe bleeding, stroke) that immediately dispatches a **108 Ambulance** and escalates to the **Frontline Rapid Response Queue**.
   - Explicit **ABHA consent** verification, **HFR/HPR** verified facility & doctor registries, and strict non-diagnostic / no-prescription boundaries.
3. **One-Click & Conversational Appointment Cancellation:**
   - Citizens can cancel any physical or teleconsultation booking via voice, chat, or the UI (`POST /api/bookings/cancel` / `cancel_clinic_slot`), immediately releasing the slot back to `OPEN`.
4. **Connected Care Ecosystem (Hospitals, Telemedicine, Doctors & 108 Ambulance):**
   - Nearby HFR-verified hospitals with live ER/ICU bed counts and emergency contact numbers.
   - HPR-verified doctors filterable by **Physical Visit** vs. **Teleconsultation** with direct contact numbers and timings.
   - Integrated **eSanjeevani OPD**, **Tele-MANAS (14416)**, and **108 Ambulance** dispatch.
5. **Interactive Map & Guided Location:**
   - Built-in Leaflet map with hospital/clinic pins, distance & ETA calculation, landmark guidance, and one-click **Google Maps turn-by-turn navigation**.

## Backend Booking & Escalation Flow

```text
Citizen (Live Voice / Chat / UI)
   │
   ├──► [Guardrail Layer: guardrails.py]
   │       ├── Red Flag Detected ──► 108 Ambulance Dispatch (AMB-xxx)
   │       │                     └──► Priority #1 Frontline Escalation (ESC-xxx)
   │       └── Safe / Routine    ──► Gemini Agent + Tool Execution
   │
   ├──► [Booking State Machine: tools.py]
   │       OPEN ──(book_clinic_slot + UHI token)──► CONFIRMED
   │       CONFIRMED ──(cancel_clinic_slot)──► CANCELLED ──► Slot returns to OPEN
   │
   └──► [Connected Care & Map]
           ├── find_nearby_hospitals (HFR) + get_guided_directions (Google Maps)
           ├── find_doctors (Physical / Teleconsultation + Phone Numbers)
           └── get_telemedicine_services (eSanjeevani / Tele-MANAS / Video OPD)
```

## Quick Start
```bash
cd backend
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key_here"
uvicorn main:app --reload --port 8080
```
Open `index.html` in any browser (works offline in standalone demo mode or connected to `http://localhost:8080`).

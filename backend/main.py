import os
from typing import Dict, List, Optional
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agents import run_agent_turn
from live_session import proxy_gemini_live
from tools import (
    DB,
    book_clinic_slot,
    cancel_clinic_slot,
    find_doctors,
    find_nearby_hospitals,
    get_guided_directions,
    get_telemedicine_services,
    request_ambulance,
)

app = FastAPI(title="CivicHealth AI v3 — Live Voice & ABDM Public Health API", version="3.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    role: str = "customer"
    session_id: str
    message: str
    history: List[Dict[str, str]] = []
    abha_consent: bool = False
    image_base64: Optional[str] = None
    image_mime_type: Optional[str] = None


class BookingRequest(BaseModel):
    citizen_name: str
    clinic_ward: str = "Ward 14 Primary Health Centre"
    service_type: str = "General OPD"
    preferred_date: str = "2026-12-03"
    preferred_time: str = "09:30 AM"
    consultation_mode: str = "physical"
    abha_id: Optional[str] = None


class CancelRequest(BaseModel):
    booking_id: str
    reason: str = "User requested cancellation"


class AmbulanceRequest(BaseModel):
    citizen_name: str
    location_text: str
    emergency_type: str
    phone_number: str = "Not provided"


class OfficerReplyRequest(BaseModel):
    case_id: str
    officer_name: str
    reply_text: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "civichealth-ai-v3", "live_api_model": "gemini-3.8-live"}


@app.websocket("/ws/live")
async def websocket_live(websocket: WebSocket, role: str = "customer", language: str = "auto"):
    """Real-time interruptible vernacular voice endpoint powered by Gemini Live API."""
    await proxy_gemini_live(websocket, role=role, language=language)


@app.get("/api/slots")
def list_slots(date: str = "2026-12-03"):
    return {"date": date, "slots": DB["slots"].get(date, []), "bookings": DB["bookings"]}


@app.post("/api/bookings")
def create_booking(req: BookingRequest):
    return book_clinic_slot(
        citizen_name=req.citizen_name,
        clinic_ward=req.clinic_ward,
        service_type=req.service_type,
        preferred_date=req.preferred_date,
        preferred_time=req.preferred_time,
        consultation_mode=req.consultation_mode,
        abha_id=req.abha_id,
    )


@app.post("/api/bookings/cancel")
def cancel_booking(req: CancelRequest):
    return cancel_clinic_slot(booking_id=req.booking_id, reason=req.reason)


@app.get("/api/hospitals")
def list_hospitals(ward: str = "Gandhinagar", emergency_only: bool = False):
    return find_nearby_hospitals(ward_or_area=ward, emergency_only=emergency_only)


@app.get("/api/doctors")
def list_doctors(mode: str = "both", specialty: Optional[str] = None):
    return find_doctors(mode=mode, specialty=specialty)


@app.get("/api/telemedicine")
def list_telemedicine():
    return get_telemedicine_services()


@app.post("/api/ambulance")
def dispatch_ambulance(req: AmbulanceRequest):
    return request_ambulance(
        citizen_name=req.citizen_name,
        location_text=req.location_text,
        emergency_type=req.emergency_type,
        phone_number=req.phone_number,
    )


@app.get("/api/directions")
def directions(destination: str, lat: float = 23.2290, lng: float = 72.6420):
    return get_guided_directions(destination_name=destination, origin_lat=lat, origin_lng=lng)


@app.post("/api/chat")
def chat(req: ChatRequest):
    result = run_agent_turn(
        role=req.role,
        message=req.message,
        history=req.history,
        session_id=req.session_id,
        abha_consent=req.abha_consent,
        image_base64=req.image_base64,
        image_mime_type=req.image_mime_type,
    )
    return {
        "session_id": req.session_id,
        "role": req.role,
        "reply": result["reply"],
        "tool_calls": result["tool_calls"],
        "guardrail": result.get("guardrail"),
        "bookings": DB["bookings"],
        "handoff_queue": DB["handoff_queue"],
        "ambulance_dispatches": DB["ambulance_dispatches"],
    }


@app.get("/api/queue")
def get_queue():
    return {
        "handoff_queue": DB["handoff_queue"],
        "incidents": DB["incidents"],
        "ambulance_dispatches": DB["ambulance_dispatches"],
    }


@app.post("/api/handoff/reply")
def officer_reply(req: OfficerReplyRequest):
    for item in DB["handoff_queue"]:
        if item["case_id"] == req.case_id:
            item["status"] = "OFFICER_RESPONDED"
            item["officer_reply"] = req.reply_text
            item["handled_by"] = req.officer_name
            return {"updated": True, "case": item}
    return {"updated": False}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))

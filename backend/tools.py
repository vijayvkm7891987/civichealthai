import datetime
import math
import uuid
from typing import Any, Dict, List, Optional

# In-memory store for local dev; swap with google.cloud.firestore.Client() in production
DB: Dict[str, Any] = {
    "tickets": {
        "REQ-2026-8841": {
            "id": "REQ-2026-8841",
            "type": "Water Quality & Chlorination Check",
            "ward": "Ward 14 - North Zone",
            "status": "IN_PROGRESS",
            "eta": "Today, 17:30 IST",
        }
    },
    "slots": {
        "2026-12-03": [
            {"slot_id": "SLT-101", "time": "09:30 AM", "clinic": "Ward 14 Primary Health Centre", "doctor": "Dr. A. Mehta", "mode": "physical", "status": "OPEN", "wait_mins": 5},
            {"slot_id": "SLT-102", "time": "11:00 AM", "clinic": "Ward 14 Primary Health Centre", "doctor": "Dr. R. Nair", "mode": "teleconsultation", "status": "OPEN", "wait_mins": 5},
            {"slot_id": "SLT-103", "time": "02:30 PM", "clinic": "Sector 6 Urban Health Clinic", "doctor": "Dr. P. Deshmukh", "mode": "physical", "status": "LIMITED", "wait_mins": 15},
            {"slot_id": "SLT-104", "time": "04:45 PM", "clinic": "Ward 14 Primary Health Centre", "doctor": "Dr. A. Mehta", "mode": "teleconsultation", "status": "OPEN", "wait_mins": 10},
        ],
        "2026-12-04": [
            {"slot_id": "SLT-201", "time": "10:00 AM", "clinic": "Ward 14 Primary Health Centre", "doctor": "Dr. S. Kulkarni", "mode": "physical", "status": "OPEN", "wait_mins": 5},
            {"slot_id": "SLT-202", "time": "12:15 PM", "clinic": "Sector 6 Urban Health Clinic", "doctor": "Dr. N. Patel", "mode": "teleconsultation", "status": "OPEN", "wait_mins": 8},
        ],
    },
    "bookings": [],
    "hospitals": [
        {
            "hospital_id": "HOSP-001",
            "hfr_id": "IN2400018291",
            "name": "Civil Hospital Gandhinagar",
            "type": "Government Multi-Specialty & Trauma",
            "ward": "Sector 12",
            "phone": "+91-79-23221931",
            "emergency_phone": "108",
            "er_beds_available": 14,
            "icu_beds_available": 4,
            "telemedicine_enabled": True,
            "lat": 23.2237,
            "lng": 72.6490,
            "address": "Sector 12, Near Pathikashram, Gandhinagar, Gujarat 382016",
            "landmarks": "Opposite Pathikashram Bus Depot; take GH Road straight for 1.2 km.",
        },
        {
            "hospital_id": "HOSP-002",
            "hfr_id": "IN2400019402",
            "name": "Ward 14 Primary Health Centre (PHC)",
            "type": "Municipal Primary Health Clinic",
            "ward": "Ward 14 - North Zone",
            "phone": "+91-79-23245110",
            "emergency_phone": "108",
            "er_beds_available": 6,
            "icu_beds_available": 0,
            "telemedicine_enabled": True,
            "lat": 23.2355,
            "lng": 72.6368,
            "address": "Sector 6 Main Road, Ward 14, Gandhinagar, Gujarat 382006",
            "landmarks": "200m east of Sector 6 Community Hall.",
        },
        {
            "hospital_id": "HOSP-003",
            "hfr_id": "IN2400021108",
            "name": "Apollo Hospitals Gandhinagar",
            "type": "Tertiary Care & 24x7 Cardiac/Emergency",
            "ward": "Bhat / Airport Road",
            "phone": "+91-79-66701800",
            "emergency_phone": "+91-79-66701866",
            "er_beds_available": 18,
            "icu_beds_available": 7,
            "telemedicine_enabled": True,
            "lat": 23.1098,
            "lng": 72.6256,
            "address": "Plot No. 1A, Bhat GIDC Estate, Gandhinagar, Gujarat 382428",
            "landmarks": "On Ahmedabad-Gandhinagar Highway near Indira Bridge.",
        },
    ],
    "doctors": [
        {
            "doctor_id": "DOC-01",
            "hpr_id": "HPR-24-882910",
            "name": "Dr. A. Mehta",
            "specialty": "General Medicine & Fever Clinic",
            "facility": "Ward 14 Primary Health Centre",
            "modes": ["physical", "teleconsultation"],
            "phone": "+91-79-23245110 (Ext. 102)",
            "teleconsult_url": "https://esanjeevani.mohfw.gov.in/",
            "timings": "Mon-Sat, 09:00 AM - 05:00 PM",
        },
        {
            "doctor_id": "DOC-02",
            "hpr_id": "HPR-24-773412",
            "name": "Dr. R. Nair",
            "specialty": "Pediatrics & Immunization",
            "facility": "Ward 14 Primary Health Centre",
            "modes": ["teleconsultation", "physical"],
            "phone": "+91-79-23245110 (Ext. 105)",
            "teleconsult_url": "https://esanjeevani.mohfw.gov.in/",
            "timings": "Mon-Sat, 10:00 AM - 04:00 PM",
        },
        {
            "doctor_id": "DOC-03",
            "hpr_id": "HPR-24-901244",
            "name": "Dr. P. Deshmukh",
            "specialty": "Internal Medicine & Chronic Care",
            "facility": "Civil Hospital Gandhinagar",
            "modes": ["physical"],
            "phone": "+91-79-23221931 (Ext. 210)",
            "teleconsult_url": None,
            "timings": "Mon-Fri, 09:30 AM - 03:30 PM",
        },
        {
            "doctor_id": "DOC-04",
            "hpr_id": "HPR-24-664018",
            "name": "Dr. N. Patel",
            "specialty": "Gynecology & Maternal Health",
            "facility": "Sector 6 Urban Health Clinic",
            "modes": ["teleconsultation", "physical"],
            "phone": "+91-79-23248820",
            "teleconsult_url": "https://esanjeevani.mohfw.gov.in/",
            "timings": "Mon-Sat, 11:00 AM - 06:00 PM",
        },
    ],
    "telemedicine_services": [
        {
            "service_id": "TM-01",
            "name": "eSanjeevani National Telemedicine OPD (ABDM Integrated)",
            "coverage": "Free Government Doctor Video Consultation",
            "hours": "08:00 AM - 08:00 PM IST (All Days)",
            "helpline": "14477",
            "url": "https://esanjeevani.mohfw.gov.in/",
        },
        {
            "service_id": "TM-02",
            "name": "Tele-MANAS Mental Health Helpline",
            "coverage": "24x7 Vernacular Counseling & Crisis Support",
            "hours": "24x7",
            "helpline": "14416 / 1-800-891-4416",
            "url": "https://telemanas.mohfw.gov.in/",
        },
        {
            "service_id": "TM-03",
            "name": "CivicHealth Instant Clinic Teleconsultation",
            "coverage": "Direct Video Link with Ward PHC Doctors",
            "hours": "09:00 AM - 06:00 PM IST",
            "helpline": "+91-79-23245110",
            "url": "https://meet.jit.si/CivicHealth-Ward14-TeleOPD",
        },
    ],
    "ambulance_dispatches": [],
    "handoff_queue": [],
    "incidents": [],
    "sops": {
        "SOP-WB-04": {
            "code": "SOP-WB-04 (Rev 2026.2)",
            "title": "Acute Waterborne Cluster Investigation",
            "steps": [
                "Deploy rapid response team within 2 hours for >=3 linked GI/febrile cases in one ward.",
                "Collect paired water samples (source + household tap) for residual chlorine and coliform testing.",
                "Issue immediate boil-water advisory and distribute ORS + chlorine tablets.",
            ],
        },
        "SOP-VB-11": {
            "code": "SOP-VB-11 (Rev 2026.1)",
            "title": "Dengue / Vector Larval Containment",
            "steps": [
                "Conduct indoor/outdoor larval survey within 100m radius of index case.",
                "Apply temephos larvicide to non-potable water containers and log GPS coordinates.",
            ],
        },
        "SOP-EMG-01": {
            "code": "SOP-EMG-01 (ABDM / 108 Protocol)",
            "title": "Critical Red-Flag & Ambulance Escalation",
            "steps": [
                "Immediately dispatch 108 ALS/BLS ambulance and share GPS coordinates.",
                "Alert nearest HFR-registered Emergency Department with triage summary.",
                "Maintain live voice connection with citizen until paramedics arrive.",
            ],
        },
    },
}


# --- CUSTOMER AGENT TOOLS ---


def lookup_service_request(request_id: str) -> Dict[str, Any]:
    """Look up the live status of a citizen public health or sanitation request."""
    ticket = DB["tickets"].get(request_id.upper())
    if not ticket:
        return {"found": False, "message": f"No request found matching {request_id}."}
    return {"found": True, "ticket": ticket}


def get_available_slots(preferred_date: str = "2026-12-03", clinic_ward: str = "Ward 14 Primary Health Centre") -> Dict[str, Any]:
    """Retrieve all clinic appointment slots (physical & teleconsultation), wait times, and doctor details for a date (YYYY-MM-DD)."""
    day_slots = DB["slots"].get(preferred_date, DB["slots"]["2026-12-03"])
    open_slots = [s for s in day_slots if s["status"] != "BOOKED"]
    return {
        "date": preferred_date,
        "clinic": clinic_ward,
        "total_open": len(open_slots),
        "all_slots": day_slots,
        "recommendation": "Morning slots (09:30 AM - 11:00 AM) have the shortest wait times (~5 mins).",
    }


def book_clinic_slot(
    citizen_name: str,
    clinic_ward: str,
    service_type: str,
    preferred_date: str,
    preferred_time: str = "09:30 AM",
    consultation_mode: str = "physical",
    abha_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Book a primary health clinic appointment (physical visit or teleconsultation) with UHI/ABDM token."""
    day_slots = DB["slots"].get(preferred_date, DB["slots"]["2026-12-03"])
    matched_slot = None
    for s in day_slots:
        if s["time"].lower() == preferred_time.lower():
            if s["status"] == "BOOKED":
                return {
                    "confirmed": False,
                    "reason": f"Slot {preferred_time} on {preferred_date} is already booked. Please select another open slot.",
                }
            s["status"] = "BOOKED"
            matched_slot = s
            break

    booking_id = f"APT-{uuid.uuid4().hex[:6].upper()}"
    record = {
        "confirmed": True,
        "status": "CONFIRMED",
        "booking_id": booking_id,
        "uhi_token": f"UHI-{uuid.uuid4().hex[:8].upper()}",
        "citizen_name": citizen_name,
        "abha_id": abha_id or "NOT_LINKED (Consent Pending)",
        "clinic_ward": matched_slot["clinic"] if matched_slot else clinic_ward,
        "doctor": matched_slot["doctor"] if matched_slot else "Assigned Duty Doctor",
        "service_type": service_type,
        "consultation_mode": matched_slot["mode"] if matched_slot else consultation_mode,
        "scheduled_date": preferred_date,
        "scheduled_time": preferred_time,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    DB["bookings"].insert(0, record)
    return record


def cancel_clinic_slot(booking_id: str, reason: str = "User requested cancellation") -> Dict[str, Any]:
    """Cancel an existing clinic or teleconsultation booking by booking_id and release the slot back to OPEN."""
    target = None
    for b in DB["bookings"]:
        if b["booking_id"].upper() == booking_id.upper():
            target = b
            break

    if not target:
        return {"cancelled": False, "message": f"Booking {booking_id} not found."}
    if target.get("status") == "CANCELLED":
        return {"cancelled": False, "message": f"Booking {booking_id} is already cancelled."}

    target["status"] = "CANCELLED"
    target["cancellation_reason"] = reason
    target["cancelled_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    # Release the slot back to OPEN
    day_slots = DB["slots"].get(target["scheduled_date"], [])
    for s in day_slots:
        if s["time"].lower() == target["scheduled_time"].lower():
            s["status"] = "OPEN"
            break

    return {
        "cancelled": True,
        "booking_id": target["booking_id"],
        "released_slot": f"{target['scheduled_date']} at {target['scheduled_time']}",
        "reason": reason,
        "message": f"Appointment {target['booking_id']} has been cancelled and the slot is now open for other citizens.",
    }


def find_nearby_hospitals(
    ward_or_area: str = "Gandhinagar",
    emergency_only: bool = False,
) -> Dict[str, Any]:
    """Find nearby HFR-registered hospitals and clinics with ER/ICU beds, phone numbers, and map coordinates."""
    hospitals = DB["hospitals"]
    if emergency_only:
        hospitals = [h for h in hospitals if h["er_beds_available"] > 0]
    return {
        "query_area": ward_or_area,
        "count": len(hospitals),
        "hospitals": hospitals,
    }


def find_doctors(
    mode: str = "both",
    specialty: Optional[str] = None,
) -> Dict[str, Any]:
    """Find HPR-verified doctors for physical visit, teleconsultation, or both, including direct contact numbers."""
    results = []
    for doc in DB["doctors"]:
        mode_match = (mode.lower() == "both") or (mode.lower() in doc["modes"])
        spec_match = (not specialty) or (specialty.lower() in doc["specialty"].lower())
        if mode_match and spec_match:
            results.append(doc)
    return {"mode_filter": mode, "specialty_filter": specialty, "doctors": results or DB["doctors"]}


def get_telemedicine_services() -> Dict[str, Any]:
    """Retrieve available telemedicine and teleconsultation services (eSanjeevani, Tele-MANAS, Clinic Video OPD) with helplines."""
    return {"services": DB["telemedicine_services"]}


def request_ambulance(
    citizen_name: str,
    location_text: str,
    emergency_type: str,
    phone_number: str = "Not provided",
) -> Dict[str, Any]:
    """Dispatch a 108 Emergency Ambulance and log an urgent escalation."""
    dispatch_id = f"AMB-{uuid.uuid4().hex[:6].upper()}"
    record = {
        "dispatch_id": dispatch_id,
        "citizen_name": citizen_name,
        "location": location_text,
        "emergency_type": emergency_type,
        "phone_number": phone_number,
        "ambulance_unit": "GJ-18-G-1084 (ALS Unit)",
        "eta_minutes": 8,
        "helplines": {"ambulance": "108", "national_emergency": "112"},
        "status": "DISPATCHED",
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    DB["ambulance_dispatches"].insert(0, record)
    return record


def get_guided_directions(
    destination_name: str,
    origin_lat: float = 23.2290,
    origin_lng: float = 72.6420,
) -> Dict[str, Any]:
    """Provide guided map directions, distance, landmarks, and a Google Maps navigation link to a hospital or clinic."""
    dest = None
    for h in DB["hospitals"]:
        if destination_name.lower() in h["name"].lower() or destination_name.lower() in h["ward"].lower():
            dest = h
            break
    if not dest:
        dest = DB["hospitals"][0]

    # Haversine distance in km
    r = 6371.0
    dlat = math.radians(dest["lat"] - origin_lat)
    dlng = math.radians(dest["lng"] - origin_lng)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(origin_lat)) * math.cos(math.radians(dest["lat"])) * math.sin(dlng / 2) ** 2
    dist_km = round(r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)
    eta_mins = max(3, int(dist_km * 3.2))

    maps_url = (
        f"https://www.google.com/maps/dir/?api=1"
        f"&origin={origin_lat},{origin_lng}"
        f"&destination={dest['lat']},{dest['lng']}"
        f"&travelmode=driving"
    )
    return {
        "destination": dest["name"],
        "address": dest["address"],
        "phone": dest["phone"],
        "distance_km": dist_km,
        "estimated_drive_mins": eta_mins,
        "landmark_guidance": dest["landmarks"],
        "coordinates": {"lat": dest["lat"], "lng": dest["lng"]},
        "google_maps_url": maps_url,
    }


def triage_symptom_cluster(
    symptoms: List[str], affected_count: int, ward: str, duration_hours: int
) -> Dict[str, Any]:
    """Evaluate symptom severity and epidemiological cluster thresholds."""
    red_flags = {"difficulty breathing", "chest pain", "bloody diarrhea", "unconscious", "stroke", "severe bleeding"}
    has_red_flag = any(s.lower() in red_flags for s in symptoms)
    is_cluster = affected_count >= 3

    urgency = "ROUTINE"
    if has_red_flag or (is_cluster and duration_hours >= 12):
        urgency = "CRITICAL"
    elif is_cluster or duration_hours >= 48:
        urgency = "HIGH"

    return {
        "urgency": urgency,
        "is_cluster_alert": is_cluster,
        "recommended_sop": "SOP-EMG-01" if has_red_flag else ("SOP-WB-04" if is_cluster else "SOP-GEN-01"),
        "escalate_immediately": urgency in {"CRITICAL", "HIGH"},
    }


def escalate_to_frontline(
    session_id: str, citizen_summary: str, urgency: str, ward: str
) -> Dict[str, Any]:
    """Escalate an urgent citizen conversation or clinical image to the Frontline Officer queue."""
    case_id = f"ESC-{uuid.uuid4().hex[:5].upper()}"
    record = {
        "case_id": case_id,
        "session_id": session_id,
        "summary": citizen_summary,
        "urgency": urgency.upper(),
        "ward": ward,
        "status": "AWAITING_OFFICER",
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    DB["handoff_queue"].insert(0, record)
    return {"escalated": True, "case_id": case_id, "queue_position": 1}


# --- FRONTLINE AGENT TOOLS ---


def search_health_sop(topic_or_code: str) -> Dict[str, Any]:
    """Retrieve official public health Standard Operating Procedures by code or keyword."""
    query = topic_or_code.lower()
    matches = [
        sop
        for code, sop in DB["sops"].items()
        if query in code.lower()
        or query in sop["title"].lower()
        or any(query in s.lower() for s in sop["steps"])
    ]
    return {"matches": matches or list(DB["sops"].values())}


def summarize_case_handoff(case_id: str) -> Dict[str, Any]:
    """Fetch full context and triage metadata for an escalated citizen case."""
    for item in DB["handoff_queue"]:
        if item["case_id"] == case_id.upper():
            return {"found": True, "case": item}
    return {"found": False, "queue": DB["handoff_queue"]}


def file_field_incident(
    officer_id: str, ward: str, category: str, findings: str, samples_collected: bool
) -> Dict[str, Any]:
    """Create a structured epidemiological or sanitation field inspection record."""
    incident_id = f"INC-{uuid.uuid4().hex[:6].upper()}"
    incident = {
        "incident_id": incident_id,
        "officer_id": officer_id,
        "ward": ward,
        "category": category,
        "findings": findings,
        "samples_collected": samples_collected,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    DB["incidents"].append(incident)
    return {"recorded": True, "incident": incident}


CUSTOMER_TOOLS = [
    lookup_service_request,
    get_available_slots,
    book_clinic_slot,
    cancel_clinic_slot,
    find_nearby_hospitals,
    find_doctors,
    get_telemedicine_services,
    request_ambulance,
    get_guided_directions,
    triage_symptom_cluster,
    escalate_to_frontline,
]

FRONTLINE_TOOLS = [
    search_health_sop,
    summarize_case_handoff,
    file_field_incident,
    find_nearby_hospitals,
    request_ambulance,
]

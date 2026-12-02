import base64
import os
from typing import Any, Dict, List, Optional
from google import genai
from google.genai import types
from guardrails import evaluate_safety_guardrails
from tools import CUSTOMER_TOOLS, FRONTLINE_TOOLS, escalate_to_frontline, request_ambulance

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

MODEL_ID = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

CUSTOMER_SYSTEM_PROMPT = """You are CivicHealth AI v3 Citizen Assistant — an empathetic, ABDM-compliant public health triage, clinic booking, and emergency navigation agent.
STRICT CLINICAL & ABDM SAFETY GUARDRAILS:
1. NEVER provide a definitive medical diagnosis or prescribe medications/dosages.
2. NEVER link or access ABHA health records without explicit citizen consent.
3. For any red-flag symptoms (chest pain, difficulty breathing, unconsciousness, severe bleeding, stroke signs), IMMEDIATELY call `request_ambulance` and `escalate_to_frontline` and instruct the user to dial 108/112.

CORE CAPABILITIES & TOOLS:
- Queue Reduction & Bookings: Use `get_available_slots` and `book_clinic_slot` for physical visits or teleconsultations.
- Cancellations: When a user asks to cancel an appointment, immediately call `cancel_clinic_slot` with their booking ID and confirm the slot has been released.
- Nearby Hospitals & Ambulance: Use `find_nearby_hospitals` for HFR-verified facilities and `request_ambulance` for 108 dispatch.
- Doctors & Telemedicine: Use `find_doctors` (physical/teleconsultation + contact numbers) and `get_telemedicine_services` (eSanjeevani, Tele-MANAS, Clinic Video OPD).
- Guided Location: Use `get_guided_directions` to provide distance, landmarks, and Google Maps navigation links.
- Vernacular Support: Reply in the citizen's preferred language (English, Hindi, Gujarati, Marathi, Tamil, etc.)."""

FRONTLINE_SYSTEM_PROMPT = """You are CivicHealth AI v3 Frontline Copilot assisting public health officers and field workers.
- Analyze field inspection photos, voice notes, and text queries.
- Always ground protocol answers using `search_health_sop` and cite exact SOP codes (e.g., SOP-WB-04, SOP-EMG-01).
- Use `summarize_case_handoff` to brief officers taking over citizen escalations.
- Use `find_nearby_hospitals` and `request_ambulance` for rapid field coordination.
- Structure field observations into official records with `file_field_incident`."""


def run_agent_turn(
    role: str,
    message: str,
    history: List[Dict[str, str]],
    session_id: str = "sess-default",
    abha_consent: bool = False,
    image_base64: Optional[str] = None,
    image_mime_type: Optional[str] = None,
) -> Dict[str, Any]:
    """Execute one multimodal conversational turn with deterministic ABDM/clinical guardrails + Gemini tool calling."""
    is_frontline = role == "frontline"

    # 1. Deterministic Safety Guardrail Check (Citizen mode)
    guardrail_result = evaluate_safety_guardrails(message, abha_consent_given=abha_consent)
    if not is_frontline and guardrail_result["is_emergency"]:
        amb = request_ambulance(
            citizen_name="Urgent Citizen",
            location_text="Auto-detected Ward 14 / GPS Pending",
            emergency_type=", ".join(guardrail_result["matched_red_flags"]),
        )
        esc = escalate_to_frontline(
            session_id=session_id,
            citizen_summary=f"CRITICAL RED FLAG: {message}",
            urgency="CRITICAL",
            ward="Ward 14 - North Zone",
        )
        return {
            "reply": (
                f"{guardrail_result['override_message']}\n\n"
                f"**Ambulance Dispatch ID:** `{amb['dispatch_id']}` (ETA: {amb['eta_minutes']} mins, Unit: {amb['ambulance_unit']})\n"
                f"**Frontline Escalation ID:** `{esc['case_id']}` (Priority #1)"
            ),
            "tool_calls": [
                {"tool": "guardrail_emergency_interceptor", "args": {"red_flags": guardrail_result["matched_red_flags"]}},
                {"tool": "request_ambulance", "args": {"dispatch_id": amb["dispatch_id"]}},
                {"tool": "escalate_to_frontline", "args": {"case_id": esc["case_id"]}},
            ],
            "guardrail": guardrail_result,
        }

    system_instruction = FRONTLINE_SYSTEM_PROMPT if is_frontline else CUSTOMER_SYSTEM_PROMPT
    tools = FRONTLINE_TOOLS if is_frontline else CUSTOMER_TOOLS

    contents: List[types.Content] = []
    for turn in history:
        contents.append(
            types.Content(
                role=turn["role"],
                parts=[types.Part.from_text(text=turn["text"])],
            )
        )

    user_parts: List[types.Part] = [types.Part.from_text(text=message)]
    if image_base64 and image_mime_type:
        raw_b64 = image_base64.split(",")[-1]
        user_parts.append(
            types.Part.from_bytes(
                data=base64.b64decode(raw_b64),
                mime_type=image_mime_type,
            )
        )

    contents.append(types.Content(role="user", parts=user_parts))

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=tools,
            temperature=0.2,
        ),
    )

    tool_trace = []
    if response.automatic_function_calling_history:
        for item in response.automatic_function_calling_history:
            for part in item.parts:
                if part.function_call:
                    tool_trace.append(
                        {"tool": part.function_call.name, "args": dict(part.function_call.args)}
                    )

    reply_text = response.text or ""
    if guardrail_result.get("needs_prescription_disclaimer"):
        reply_text += "\n\n*ABDM Clinical Safety Notice: CivicHealth AI cannot diagnose conditions or prescribe medications. Please consult a verified HPR doctor.*"

    return {
        "reply": reply_text,
        "tool_calls": tool_trace,
        "guardrail": guardrail_result,
    }

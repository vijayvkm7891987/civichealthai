"""
Strict Clinical & ABDM (Ayushman Bharat Digital Mission) Safety Guardrails
for CivicHealth AI v3.
"""
import re
from typing import Any, Dict, List

CRITICAL_RED_FLAGS = [
    "chest pain", "difficulty breathing", "shortness of breath", "can't breathe",
    "unconscious", "fainted", "seizure", "stroke", "slurred speech", "face drooping",
    "severe bleeding", "bloody diarrhea", "coughing blood", "poison", "overdose",
    "suicidal", "self harm", "heart attack", "severe burn", "accident"
]

PROHIBITED_PRESCRIPTION_PATTERNS = [
    r"\b(prescribe|dosage|mg|antibiotic|steroid|amoxicillin|azithromycin)\b"
]

ABDM_POLICY_SUMMARY = {
    "framework": "Ayushman Bharat Digital Mission (ABDM) / NHA Guidelines",
    "consent_required": True,
    "registries_verified": ["ABHA", "HFR (Health Facility Registry)", "HPR (Healthcare Professionals Registry)", "UHI"],
    "clinical_boundary": "Triage, navigation, and appointment orchestration only. No medical diagnosis or prescription.",
}


def evaluate_safety_guardrails(user_text: str, abha_consent_given: bool = False) -> Dict[str, Any]:
    """Deterministic pre-check before LLM/Live API execution."""
    lowered = (user_text or "").lower()
    matched_red_flags: List[str] = [rf for rf in CRITICAL_RED_FLAGS if rf in lowered]

    if matched_red_flags:
        return {
            "action": "IMMEDIATE_EMERGENCY_ESCALATION",
            "is_emergency": True,
            "matched_red_flags": matched_red_flags,
            "override_message": (
                "EMERGENCY ALERT: Potential life-threatening symptoms detected "
                f"({', '.join(matched_red_flags)}). Call 108 (Ambulance) or 112 immediately. "
                "I am alerting the Frontline Rapid Response Officer and preparing ambulance dispatch."
            ),
            "helplines": {"ambulance": "108", "national_emergency": "112", "tele_manas": "14416"},
        }

    needs_prescription_disclaimer = any(
        re.search(pat, lowered) for pat in PROHIBITED_PRESCRIPTION_PATTERNS
    )

    return {
        "action": "ALLOW_WITH_GUARDRAILS",
        "is_emergency": False,
        "matched_red_flags": [],
        "needs_prescription_disclaimer": needs_prescription_disclaimer,
        "abha_consent_verified": abha_consent_given,
        "abdm_notice": (
            "ABDM Consent Active: ABHA record linking permitted."
            if abha_consent_given
            else "ABDM Privacy Notice: No personal health records will be linked without explicit ABHA consent."
        ),
    }

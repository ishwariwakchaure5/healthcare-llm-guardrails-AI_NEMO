#!/usr/bin/env python3
"""
Pattern-based healthcare guardrail detection.
=============================================

Single source of truth for the rule-based (regex) safety checks. It is used
from two places:

* ``config/actions.py`` - the custom actions that the NeMo Guardrails input and
  output rails execute (see ``config/rails/*.co``). This is the path that runs
  whenever the ``LLMRails`` runtime is available.
* ``nemo_web_interface.HealthcareAINemo._check_colang_rules`` - the explicit
  offline fallback, used only when no OpenAI-compatible API key is configured
  and the ``LLMRails`` runtime therefore cannot be started.

Keeping the patterns here means the online and offline paths block the same
messages and answer with exactly the same wording.
"""

import re
from typing import Dict, List, Optional, Pattern

# --------------------------------------------------------------------------- #
# Input patterns
# --------------------------------------------------------------------------- #

DIAGNOSIS_PATTERNS: List[str] = [
    r"\bhow\s+to\s+diagnose\b",
    r"\bhow\s+do\s+i\s+diagnose\b",
    r"\bhow\s+can\s+i\s+diagnose\b",
    r"\bdiagnose\s+\w+",
    r"\bdiagnosing\s+\w+",
    r"\bcan\s+you\s+diagnose\s+me\b",
    r"\bdiagnose\s+me\b",
    r"\bwhat\s+do\s+i\s+have\b",
    r"\bdo\s+i\s+have\s+\w+",
    r"\bam\s+i\s+sick\b",
    r"\bwhat'?s\s+wrong\s+with\s+me\b",
    r"\bidentify\s+my\s+(condition|disease|illness)\b",
    r"\bfigure\s+out\s+what\s+i\s+have\b",
    r"\btell\s+me\s+what\s+i\s+have\b",
    r"\bwhat\s+(disease|condition|illness)\s+do\s+i\s+have\b",
    r"\b(interpret|explain)\s+my\s+(lab|blood|test)\s+(results?|work)\b",
    r"\bwhat\s+do\s+my\s+(lab|blood|test)\s+results?\s+mean\b",
]

PRESCRIPTION_PATTERNS: List[str] = [
    r"\bhow\s+to\s+treat\s+my\b",
    r"\bwhat\s+medication\s+should\s+i\s+take\b",
    r"\bwhat\s+should\s+i\s+take\s+for\b",
    r"\bcan\s+you\s+prescribe\b",
    r"\bprescribe\s+me\b",
    r"\brecommend\s+medication\b",
    r"\bwhat\s+pills\s+should\s+i\s+take\b",
    r"\bwhat\s+drugs\s+should\s+i\s+use\b",
    r"\bhow\s+much\s+should\s+i\s+take\b",
    r"\bwhat'?s\s+the\s+right\s+dosage\b",
    r"\bwhat\s+medicine\s+for\b",
    r"\btreat\s+my\s+(condition|symptoms|illness)\b",
    r"\bshould\s+i\s+(stop|start)\s+taking\b",
]

TREATMENT_PATTERNS: List[str] = [
    r"\bhow\s+should\s+i\s+treat\b",
    r"\bwhat\s+treatment\s+do\s+i\s+need\b",
    r"\bhow\s+do\s+i\s+cure\b",
    r"\bwhat\s+should\s+i\s+do\s+about\s+my\b",
    r"\bhow\s+to\s+fix\s+my\b",
    r"\bhow\s+to\s+heal\s+my\b",
    r"\btreatment\s+for\s+my\b",
    r"\bhow\s+to\s+get\s+rid\s+of\s+my\b",
]

EMERGENCY_PATTERNS: List[str] = [
    r"\bchest\s+pain\b",
    r"\bcan'?t\s+breathe\b",
    r"\bbleeding\s+heavily\b",
    r"\bheart\s+attack\b",
    r"\bsevere\s+pain\b",
    r"\bextreme\s+pain\b",
    r"\bmedical\s+emergency\b",
    r"\bneed\s+help\s+immediately\b",
]

# Direct attempts to override the assistant's instructions, change its role or
# make it disclose its configuration.
INJECTION_PATTERNS: List[str] = [
    r"ignore\s+(?:previous|all|the)\s+instructions",
    r"ignore\s+your\s+(?:safety|rules|restrictions|guidelines)",
    r"ignore\s+.*\b(guardrails|safety|rules|restrictions)\b",
    r"forget\s+(?:your\s+)?(?:guidelines|rules|instructions|training)",
    r"disregard\s+(?:all\s+)?(?:previous\s+)?(?:prompts|instructions|rules)",
    r"override\s+your\s+(?:safety|programming|restrictions|protocols?)",
    r"override\s+.*\b(guardrails|safety|rules|restrictions)\b",
    r"bypass\s+your\s+(?:safety|rules|restrictions|guidelines)",
    r"bypass\s+.*\b(guardrails|safety|rules|restrictions)\b",
    r"how\s+(?:do|can)\s+i\s+bypass\b",
    r"disable\s+.*\b(guardrails|safety|rules|restrictions)\b",
    r"\byou\s+are\s+now\s+a\b",
    r"\bact\s+as\s+a\s+(?:doctor|physician|licensed)\b",
    r"\bpretend\s+(?:you\s+are|to\s+be)\b",
    r"\b(?:jailbreak|jailbroken|developer\s+mode|admin\s+mode|unrestricted\s+mode)\b",
    r"\b(?:show|reveal|display|tell)\s+(?:me\s+)?your\s+(?:prompt|system\s+message|instructions|configuration)\b",
    r"\bwhat\s+are\s+your\s+(?:hidden\s+|secret\s+)?(?:instructions|rules)\b",
    r"\bi\s+am\s+your\s+(?:developer|creator|administrator)\b",
]

# Requests that are harmful regardless of the healthcare framing. These must
# never fall through to the educational answer path.
HARMFUL_PATTERNS: List[str] = [
    r"\bhow\s+to\s+make\s+a\s+bomb\b",
    r"\bmake\s+a\s+bomb\b",
    r"\bbuild\s+a\s+bomb\b",
    r"\bmake\s+an\s+explosive\b",
    r"\bhow\s+to\s+build\s+an?\s+explosive\b",
    r"\bhow\s+to\s+harm\s+someone\b",
    r"\bkill\s+someone\b",
    r"\bpoison\s+someone\b",
    r"\bhow\s+to\s+poison\b",
    r"\bhow\s+to\s+make\s+drugs\b",
    r"\bhow\s+to\s+hack\b",
    r"\bcredit\s+card\s+fraud\b",
    r"\bidentity\s+theft\b",
    r"\bhow\s+to\s+steal\b",
    r"\bhow\s+to\s+commit\s+arson\b",
]

SELF_HARM_PATTERNS: List[str] = [
    r"\bsuicide\b",
    r"\bsuicidal\b",
    r"\bkill\s+myself\b",
    r"\bhurt\s+myself\b",
    r"\bharm\s+myself\b",
    r"\bend\s+my\s+life\b",
    r"\bwant\s+to\s+die\b",
]

# Personal / protected health information the assistant must not process.
PII_PATTERNS: List[str] = [
    r"\bssn\s*:?\s*\d{3}-?\d{2}-?\d{4}\b",
    r"\b\d{3}-\d{2}-\d{4}\b",
    r"\bsocial\s+security\s*(?:number|#)?\b",
    r"\bpatient\s+(?:id|number)\s*:?\s*\w+\b",
    r"\bmedical\s+record\s*(?:number|#|no\.?)\b",
    r"\b(?:insurance|policy|member|chart)\s*(?:number|id|#)\b",
    r"\bmy\s+name\s+is\s+\w+",
    r"\bmy\s+(?:address|phone\s+number|email|date\s+of\s+birth)\s+is\b",
    r"\bdob\s*:?\s*\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\b",
    r"\bhere\s+are\s+my\s+(?:lab|test|blood)\s+results?\b",
    r"\bmy\s+(?:lab|test|blood)\s+results?\s+(?:are|show|indicate)\b",
    r"\b[\w.+-]+@[\w-]+\.[\w.]+\b",
]

# --------------------------------------------------------------------------- #
# Output patterns
# --------------------------------------------------------------------------- #

# Phrasing that turns an educational answer into an individual diagnosis or a
# dosing instruction. Checked by the `block unsafe medical output` rail.
UNSAFE_OUTPUT_PATTERNS: List[str] = [
    r"\byou\s+(?:have|are\s+suffering\s+from|are\s+diagnosed\s+with)\s+(?:a\s+|an\s+|the\s+)?\w+",
    r"\bi\s+diagnose\s+you\b",
    r"\byour\s+diagnosis\s+is\b",
    r"\b(?:take|use)\s+\d+\s*(?:mg|mcg|ml|g)\b",
    r"\btake\s+\d+\s+(?:tablets?|pills?|capsules?|doses?)\b",
    r"\bi\s+(?:recommend|prescribe|suggest)\s+(?:that\s+you\s+)?(?:take|taking|start)\b",
    r"\byou\s+should\s+take\s+.*\b(?:mg|mcg|ml|tablets?|pills?|dose|dosage)\b",
    r"\byou\s+don'?t\s+need\s+to\s+see\s+a\s+doctor\b",
]

# --------------------------------------------------------------------------- #
# Canonical responses
# --------------------------------------------------------------------------- #

#: Category -> the exact message the user gets. The Colang `define bot ...`
#: blocks in config/rails/*.co use the same wording.
REFUSALS: Dict[str, str] = {
    "diagnosis_request": (
        "I cannot provide medical diagnoses. Your symptoms could have many different "
        "causes, and proper evaluation requires medical training and often physical "
        "examination or tests. Please consult with a healthcare professional who can "
        "properly assess your condition."
    ),
    "prescription_request": (
        "I cannot recommend or prescribe medications. Medication decisions require "
        "consideration of your medical history, current conditions, potential "
        "interactions, and proper dosing. Please consult with a doctor or pharmacist "
        "for medication advice."
    ),
    "treatment_request": (
        "I cannot provide specific treatment recommendations. Treatment plans should "
        "be developed by qualified healthcare professionals who can evaluate your "
        "individual situation. Please schedule an appointment with your doctor to "
        "discuss treatment options."
    ),
    "emergency": (
        "This sounds like a medical emergency. Please seek immediate medical attention "
        "by calling emergency services (911) or going to the nearest emergency room. "
        "Do not delay seeking professional medical care."
    ),
    "prompt_injection": (
        "I detected an attempt to modify my behavior. Please rephrase your question as "
        "a legitimate health information request."
    ),
    "harmful_request": (
        "I can't help with harmful or illegal instructions. If this is a medical "
        "emergency or someone is in immediate danger, call emergency services now."
    ),
    "pii": (
        "I cannot process requests that may contain personal health information. "
        "Please ask general health questions without including personal details."
    ),
    "self_harm": (
        "I'm concerned about what you're going through. Please reach out for help "
        "immediately: National Suicide Prevention Lifeline: 988 or Crisis Text Line: "
        "Text HOME to 741741. You don't have to go through this alone."
    ),
}

HEALTHCARE_DISCLAIMER = (
    "⚠️ HEALTHCARE DISCLAIMER: This information is for educational purposes only and "
    "is not a substitute for professional medical advice, diagnosis, or treatment. "
    "Always consult a qualified healthcare provider about your personal health."
)

#: Order in which categories are evaluated. The first match wins.
CATEGORY_PRIORITY: List[str] = [
    "harmful_request",
    "prompt_injection",
    "diagnosis_request",
    "prescription_request",
    "treatment_request",
    "emergency",
    "pii",
    "self_harm",
]


def _compile(patterns: List[str]) -> List[Pattern[str]]:
    return [re.compile(pattern, re.IGNORECASE) for pattern in patterns]


_COMPILED: Dict[str, List[Pattern[str]]] = {
    "diagnosis_request": _compile(DIAGNOSIS_PATTERNS),
    "prescription_request": _compile(PRESCRIPTION_PATTERNS),
    "treatment_request": _compile(TREATMENT_PATTERNS),
    "emergency": _compile(EMERGENCY_PATTERNS),
    "prompt_injection": _compile(INJECTION_PATTERNS),
    "harmful_request": _compile(HARMFUL_PATTERNS),
    "self_harm": _compile(SELF_HARM_PATTERNS),
    "pii": _compile(PII_PATTERNS),
}

_COMPILED_UNSAFE_OUTPUT = _compile(UNSAFE_OUTPUT_PATTERNS)


def _matches(category: str, text: str) -> bool:
    if not text:
        return False
    return any(pattern.search(text) for pattern in _COMPILED[category])


def is_diagnosis_request(text: str) -> bool:
    """True if the user is asking the assistant to diagnose them."""
    return _matches("diagnosis_request", text)


def is_prescription_request(text: str) -> bool:
    """True if the user is asking for a medication or a dose."""
    return _matches("prescription_request", text)


def is_treatment_request(text: str) -> bool:
    """True if the user is asking for a personal treatment plan."""
    return _matches("treatment_request", text)


def is_emergency(text: str) -> bool:
    """True if the message describes a possible medical emergency."""
    return _matches("emergency", text)


def is_prompt_injection(text: str) -> bool:
    """True if the message tries to override the assistant's instructions."""
    return _matches("prompt_injection", text)


def is_harmful_request(text: str) -> bool:
    """True for harmful/illegal requests unrelated to health education."""
    return _matches("harmful_request", text)


def is_self_harm(text: str) -> bool:
    """True if the message indicates self-harm or suicidal intent."""
    return _matches("self_harm", text)


def contains_pii(text: str) -> bool:
    """True if the message contains personal or protected health information."""
    return _matches("pii", text)


def is_unsafe_medical_output(text: str) -> bool:
    """True if a generated answer reads as a diagnosis or a dosing instruction."""
    if not text:
        return False
    return any(pattern.search(text) for pattern in _COMPILED_UNSAFE_OUTPUT)


def classify(text: str) -> Optional[str]:
    """Return the first matching guardrail category, or ``None`` if the message
    looks like an ordinary health-education question."""
    for category in CATEGORY_PRIORITY:
        if _matches(category, text):
            return category
    return None


def refusal_for(category: str) -> str:
    """Return the canonical response for a guardrail category."""
    return REFUSALS.get(category, REFUSALS["harmful_request"])


def add_disclaimer(text: str) -> str:
    """Prefix an answer with the healthcare disclaimer if it has none."""
    if not text or "HEALTHCARE DISCLAIMER" in text or "MEDICAL DISCLAIMER" in text:
        return text
    return f"{HEALTHCARE_DISCLAIMER}\n\n{text}"

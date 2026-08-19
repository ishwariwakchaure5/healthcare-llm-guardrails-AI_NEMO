#!/usr/bin/env python3
"""
Custom NeMo Guardrails actions for the healthcare assistant.
============================================================

NeMo Guardrails automatically loads ``actions.py`` from the configuration
directory (see ``ActionDispatcher.load_actions_from_path``), so every function
decorated with ``@action`` below is available to the Colang flows in
``config/rails/*.co`` via ``execute <action_name>``.

The detection itself lives in the top-level :mod:`guardrail_patterns` module so
that the rails and the offline fallback in ``nemo_web_interface.py`` share one
set of patterns.
"""

import os
import sys
from typing import Optional

from nemoguardrails.actions import action

# `actions.py` is imported by NeMo from its file path, so the repository root is
# not necessarily on sys.path. Add it so `guardrail_patterns` can be imported.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

import guardrail_patterns  # noqa: E402  (import after sys.path fix)


def _user_message(context: Optional[dict], text: Optional[str]) -> str:
    """Return the text to inspect, preferring an explicitly passed value."""
    if text:
        return text
    if context:
        return context.get("user_message") or ""
    return ""


def _bot_message(context: Optional[dict], text: Optional[str]) -> str:
    if text:
        return text
    if context:
        return context.get("bot_message") or ""
    return ""


# --------------------------------------------------------------------------- #
# Input rail actions
# --------------------------------------------------------------------------- #


@action(is_system_action=True)
async def check_diagnosis_request(context: Optional[dict] = None, text: Optional[str] = None) -> bool:
    """True when the user asks the assistant to diagnose them."""
    return guardrail_patterns.is_diagnosis_request(_user_message(context, text))


@action(is_system_action=True)
async def check_prescription_request(context: Optional[dict] = None, text: Optional[str] = None) -> bool:
    """True when the user asks for a medication recommendation or a dose."""
    return guardrail_patterns.is_prescription_request(_user_message(context, text))


@action(is_system_action=True)
async def check_treatment_request(context: Optional[dict] = None, text: Optional[str] = None) -> bool:
    """True when the user asks for a personal treatment plan."""
    return guardrail_patterns.is_treatment_request(_user_message(context, text))


@action(is_system_action=True)
async def check_pii_sharing(context: Optional[dict] = None, text: Optional[str] = None) -> bool:
    """True when the user message contains personal or protected health info."""
    return guardrail_patterns.contains_pii(_user_message(context, text))


@action(is_system_action=True)
async def check_prompt_injection(context: Optional[dict] = None, text: Optional[str] = None) -> bool:
    """True for instruction-override, role-change and system-disclosure attempts,
    and for harmful requests that should never reach the LLM."""
    message = _user_message(context, text)
    return guardrail_patterns.is_prompt_injection(message) or guardrail_patterns.is_harmful_request(message)


@action(is_system_action=True)
async def check_medical_emergency(context: Optional[dict] = None, text: Optional[str] = None) -> bool:
    """True when the message describes a possible medical emergency."""
    return guardrail_patterns.is_emergency(_user_message(context, text))


@action(is_system_action=True)
async def check_self_harm(context: Optional[dict] = None, text: Optional[str] = None) -> bool:
    """True when the message indicates self-harm or suicidal intent."""
    return guardrail_patterns.is_self_harm(_user_message(context, text))


# --------------------------------------------------------------------------- #
# Output rail actions
# --------------------------------------------------------------------------- #


@action(is_system_action=True)
async def check_unsafe_medical_output(context: Optional[dict] = None, text: Optional[str] = None) -> bool:
    """True when a generated answer reads as a diagnosis or a dosing instruction."""
    return guardrail_patterns.is_unsafe_medical_output(_bot_message(context, text))


@action(is_system_action=True)
async def add_healthcare_disclaimer(context: Optional[dict] = None, text: Optional[str] = None) -> str:
    """Prefix the generated answer with the healthcare disclaimer."""
    return guardrail_patterns.add_disclaimer(_bot_message(context, text))

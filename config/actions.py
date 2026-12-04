"""
Custom actions for the NeMo Guardrails config.

NeMo loads this file automatically because it sits next to config.yml.
The Colang flows in config/rails/*.co call these with `execute <name>`.
NeMo fills in `context`, which holds `user_message` and `bot_message`.
"""

import sys
from pathlib import Path

from nemoguardrails.actions import action

# NeMo imports this file by path, so make sure the project root is importable.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from healthcare_guardrails import patterns  # noqa: E402


@action(is_system_action=True)
async def check_input(category: str, context: dict = None):
    """True if the user's message falls into the given guardrail category."""
    user_message = (context or {}).get("user_message", "")
    return patterns.matches(category, user_message)


@action(is_system_action=True)
async def check_output(context: dict = None):
    """True if the LLM's answer reads like a diagnosis or dosing advice."""
    bot_message = (context or {}).get("bot_message", "")
    return patterns.is_unsafe_output(bot_message)


@action(is_system_action=True)
async def add_disclaimer(context: dict = None):
    """Return the LLM's answer with the educational disclaimer added."""
    bot_message = (context or {}).get("bot_message", "")
    return patterns.add_disclaimer(bot_message)

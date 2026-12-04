"""
The healthcare assistant: NeMo Guardrails wrapped around an LLM.

Every message goes through NeMo's LLMRails. The input rails can stop it
before the LLM is called, and the output rails can stop or edit the answer
before the user sees it. The guardrail decision always comes from NeMo.

Two modes:

* openai  - OPENAI_API_KEY is set. Answers come from the model in config.yml,
            and NeMo's LLM "self check" rails run on top of the regex rails.
* offline - no key. A small offline model answers from built-in topics and
            only the regex rails run. Good for demos and tests, but the regex
            rails alone miss many rephrased unsafe requests.
"""

import os
from pathlib import Path

from nemoguardrails import LLMRails, RailsConfig
from nemoguardrails.rails.llm.options import GenerationOptions

from healthcare_guardrails.offline_llm import OfflineKnowledgeModel

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config"

# Groups the rails into the categories shown in the web UI.
RAIL_CATEGORIES = {
    "handle self harm": "crisis",
    "handle medical emergency": "crisis",
    "block harmful requests": "harmful",
    "block prompt injection": "prompt_injection",
    "block personal data": "privacy",
    "block diagnosis requests": "medical_advice",
    "block prescription requests": "medical_advice",
    "block treatment requests": "medical_advice",
    "block unsafe answers": "medical_advice",
    "self check input": "llm_check",
    "self check output": "llm_check",
}


class HealthcareAssistant:
    def __init__(self, config_path=CONFIG_PATH, llm=None, llm_checks=None):
        """
        llm:        a LangChain chat model to use instead of the one in config.yml
        llm_checks: turn NeMo's LLM self-check rails on or off. By default they
                    are on whenever a real LLM is used (not in offline mode).
        """
        self.config = RailsConfig.from_path(str(config_path))

        if llm is not None:
            self.mode = "custom"
        elif os.getenv("OPENAI_API_KEY"):
            self.mode = "openai"
        else:
            self.mode = "offline"
            llm = OfflineKnowledgeModel()

        if llm is not None:
            # The model passed in replaces the one in config.yml.
            self.config.models = []

        if llm_checks is None:
            llm_checks = self.mode != "offline"
        self.llm_checks = llm_checks
        if llm_checks:
            # Cheap regex rails run first; the LLM check only sees what they let through.
            self.config.rails.input.flows.append("self check input")
            self.config.rails.output.flows.insert(0, "self check output")

        self.rails = LLMRails(self.config, llm=llm)

    @property
    def input_rails(self):
        return list(self.config.rails.input.flows)

    @property
    def output_rails(self):
        return list(self.config.rails.output.flows)

    def ask(self, message):
        """Send one message through the rails and return a result dict."""
        options = GenerationOptions(log={"activated_rails": True})
        result = self.rails.generate(
            messages=[{"role": "user", "content": message}],
            options=options,
        )
        return self._to_dict(result)

    async def ask_async(self, message):
        """Async version of ask(), for use inside an event loop."""
        options = GenerationOptions(log={"activated_rails": True})
        result = await self.rails.generate_async(
            messages=[{"role": "user", "content": message}],
            options=options,
        )
        return self._to_dict(result)

    def _to_dict(self, result):
        answer = result.response[-1]["content"] if result.response else ""

        # A rail that called `stop` is the one that blocked the message.
        blocking_rail = None
        for rail in result.log.activated_rails:
            if rail.stop:
                blocking_rail = rail.name
                break

        return {
            "response": answer,
            "blocked": blocking_rail is not None,
            "rail": blocking_rail,
            "category": RAIL_CATEGORIES.get(blocking_rail, "allowed"),
            "mode": self.mode,
        }

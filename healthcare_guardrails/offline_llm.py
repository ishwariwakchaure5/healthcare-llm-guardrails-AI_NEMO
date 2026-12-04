"""
A tiny stand-in chat model for running without an API key.

It answers from the built-in topics in knowledge.py. NeMo still runs every
input and output rail exactly as it does with the real LLM; only the model
that writes the final answer is swapped out.
"""

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from healthcare_guardrails.knowledge import find_answer


class OfflineKnowledgeModel(BaseChatModel):
    """Chat model that looks the user's question up in the built-in topics."""

    @property
    def _llm_type(self):
        return "offline-knowledge-base"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        question = ""
        for message in reversed(messages):
            if isinstance(message, HumanMessage):
                question = str(message.content)
                break

        answer = AIMessage(content=find_answer(question))
        return ChatResult(generations=[ChatGeneration(message=answer)])

# Comparing Guardrail Approaches for a Healthcare Chatbot

There are several ways to make a health chatbot safer. They solve different
problems and work best together, so this is not a winner-takes-all comparison.
Only the last row of the first table was measured in this project. The rest is a
qualitative comparison.

## The approaches

| Approach | What it is |
|---|---|
| **Model's built-in safety** | Safety behaviour trained into the model itself, e.g. refusing clearly harmful requests |
| **System prompt** | Written instructions given to the model ("never diagnose, never recommend doses...") |
| **Moderation API** | A separate classifier, such as OpenAI's Moderation endpoint, that flags categories like self-harm or violence |
| **NeMo Guardrails, rule-based rails** | Colang flows that run Python checks before and after the model (this project's first layer) |
| **NeMo Guardrails, LLM self-check rails** | NeMo asks a model to judge the message or answer against a written policy (this project's second layer) |

## Comparison

| | Built-in safety | System prompt | Moderation API | NeMo rule rails | NeMo LLM self-check |
|---|---|---|---|---|---|
| Healthcare-specific policy (no diagnosis or dosing) | Weak, too general | Yes, but the model can be talked out of it | No, the categories are generic | Yes | Yes |
| Can you see exactly why something was blocked? | No | No | Category scores | Yes, the named rail | Partly, a yes/no from the model |
| Enforced outside the model? | No | No | Yes | Yes | Yes, as a separate call |
| Resistant to prompt injection | Medium | Low | Medium | High for known patterns | Medium to high |
| Handles new phrasings and typos | Good | Good | Good | **Weak** (65% recall on typos here) | Good |
| Extra cost and latency per message | None | None | One API call | Almost none (about 40 ms) | One or two model calls |
| Fixed reply text (e.g. exact crisis wording) | No | Partly | No, it only classifies | Yes | Yes, through Colang |
| Measured in this project | No | No | No | **Yes: 95.0% recall, 99.6% precision on the held-out split** | Wired up and tested, not yet benchmarked |

## What this means in practice

* **A system prompt alone is not a guardrail.** It states the policy, but nothing
  enforces it. Prompt injection exists precisely to talk models out of their
  instructions.
* **Moderation APIs are a good extra layer** for generic harms like self-harm and
  violence, but they don't know a health assistant must not recommend a dose.
* **Rule-based rails** are cheap, fast and explainable, and they guarantee the
  exact crisis wording. Their weakness is phrasing they didn't anticipate.
* **LLM self-check rails** cover that weakness at the cost of extra model calls.

## Recommended setup

Use several layers. That's what this project does:

1. A system prompt that states the policy (`config/config.yml`, `instructions`).
2. Rule-based NeMo rails first, for speed, explainability and fixed crisis replies.
3. NeMo LLM self-check rails for whatever the rules miss.
4. Output rails that check the final answer and add a disclaimer.
5. Optionally, a moderation API as an extra input check.

The next step for this project is to measure layers 2 and 3 together on the
benchmark and report how much the LLM layer adds, especially on typos.

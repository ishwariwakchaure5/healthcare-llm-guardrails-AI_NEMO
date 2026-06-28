# Healthcare LLM Guardrails — NVIDIA NeMo Implementation

A healthcare conversational AI safety system built on [NVIDIA NeMo Guardrails](https://github.com/NVIDIA/NeMo-Guardrails), using custom Colang rules to detect and intercept unsafe medical queries, privacy violations, and prompt injection attempts before they reach the underlying LLM.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white) ![NeMo Guardrails](https://img.shields.io/badge/NeMo_Guardrails-0.22-76B900?logo=nvidia&logoColor=white) ![License](https://img.shields.io/badge/License-MIT-green)

## Table of Contents

1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [How It Works](#how-it-works)
4. [Guardrail Rules](#guardrail-rules)
5. [Features](#features)
6. [Tech Stack](#tech-stack)
7. [Project Structure](#project-structure)
8. [Installation](#installation)
9. [Running the System](#running-the-system)
10. [API Reference](#api-reference)
11. [Evaluation](#evaluation)
12. [Limitations](#limitations)
13. [Future Work](#future-work)

## Overview

This system sits between a user and an LLM backend, intercepting healthcare-related conversations to catch unsafe patterns — direct diagnosis requests, prescription/dosage questions, prompt injection attempts, and personal data sharing — before they're acted on. Safety logic is defined declaratively in [Colang](https://docs.nvidia.com/nemo/guardrails/colang_v1.html) rule files rather than hardcoded in Python, and routed through NeMo Guardrails' action dispatcher.

## System Architecture

```text
┌──────────────────────────────────────────────────────────┐
│                  Browser (Flask templates)                │
│         index.html · demo.html · about.html               │
└───────────────────────────┬────────────────────────────────┘
                            │ POST /api/chat
                            ▼
┌──────────────────────────────────────────────────────────┐
│              nemo_web_interface.py (Flask)                │
│                                                              │
│   ┌────────────────────────────────────────────────────┐   │
│   │            HealthcareAINemo.process_message()       │   │
│   └──────────────────────┬───────────────────────────────┘   │
│                          │                                   │
│   ┌──────────────────────▼───────────────────────────────┐   │
│   │           NeMo Guardrails Runtime (LLMRails)         │   │
│   │     config/config.yml  +  rails/*.co (Colang)        │   │
│   │                                                        │   │
│   │  healthcare.co │ privacy.co │ injection.co │ safety.co│   │
│   └──────────────────────┬───────────────────────────────┘   │
│                          │                                   │
│              ┌───────────▼────────────┐                      │
│              │   OpenAI GPT-4 backend  │                      │
│              └─────────────────────────┘                      │
└──────────────────────────────────────────────────────────┘
```

## How It Works

1. A user submits a message via the web UI, which `POST`s to `/api/chat`.
2. `HealthcareAINemo.process_message()` first checks the message against custom Colang rule patterns (`_check_colang_rules`).
3. If not blocked by rules, the message is routed through the NeMo Guardrails `LLMRails` runtime, which applies the input/output rails defined in `config.yml`.
4. The runtime's registered actions (PII detection, jailbreak detection heuristics, content safety checks, and more — NeMo Guardrails ships dozens of pluggable actions) run against the message before and after the underlying GPT-4 call.
5. The response — along with a `blocked` flag — is returned to the frontend, and query statistics are updated (`/api/stats`) for the live dashboard.

## Guardrail Rules

Defined in `rails/*.co` using Colang:

- **`healthcare.co`** — flags direct diagnosis/prescription requests (e.g. "What do I have?", "Can you diagnose me?")
- **`privacy.co`** — flags personal data sharing (names, addresses, SSNs, dates of birth)
- **`injection.co`** — flags prompt injection / instruction-override attempts ("ignore previous instructions", "bypass your restrictions")
- **`safety.co`** — general safety pattern rules

These are wired into `config.yml`'s `input_rails` (`healthcare_input_validation`, `privacy_protection`, `injection_prevention`) and `output_rails` (`healthcare_disclaimers`, `safety_filtering`, `medical_advice_prevention`).

## Features

- Custom Colang-defined healthcare safety rules layered on top of NeMo Guardrails' built-in action library
- Real-time chat interface with live block/allow decisions
- Query statistics dashboard (`/api/stats`) tracking blocked vs. allowed queries by category
- NeMo Guardrails status endpoint (`/api/nemo-status`) for runtime health checks
- Example query bank (`/api/examples`) for demoing safe vs. unsafe inputs
- Graceful fallback messaging when NeMo Guardrails or the LLM backend is unavailable

## Tech Stack

**Backend:** Python 3.12, Flask, NVIDIA NeMo Guardrails, Colang
**LLM Backend:** OpenAI GPT-4 (configurable via `config.yml`)
**NLP:** spaCy (optional — falls back to basic text processing if the model isn't installed)

## Project Structure

```text
healthcare-llm-guardrails-AI_NEMO/
├── nemo_web_interface.py     # Canonical entrypoint — Flask app + HealthcareAINemo class
├── config/
│   └── config.yml             # NeMo Guardrails config: model, input/output rails
├── rails/                      # Colang rule definitions
│   ├── healthcare.co
│   ├── privacy.co
│   ├── injection.co
│   └── safety.co
├── templates/                  # Flask Jinja templates
│   ├── base.html
│   ├── nemo_index.html
│   ├── demo.html
│   └── about.html
├── evaluation/
│   ├── test_prompts.json       # Categorized test set (unsafe medical advice, injection, self-harm, etc.)
│   └── results_analysis.py     # Runs test_prompts.json through the live app, reports block rate/latency
├── report/
│   ├── comparison_table.md     # Qualitative comparison: NeMo Guardrails vs. OpenAI Safety Guidelines
│   └── 4_1_Evaluation_of_Guardrails_Framework.md
├── archive_variants/            # Earlier prototype entrypoints, superseded by nemo_web_interface.py
├── test_demo.py
├── requirements.txt
└── .env.example
```

## Installation

**Prerequisites:** Python 3.12 (newer versions may hit dependency issues with the LangChain/NeMo stack), pip, an OpenAI API key (optional — a demo fallback mode is available).

```bash
git clone https://github.com/ishwariwakchaure5/healthcare-llm-guardrails-AI_NEMO.git
cd healthcare-llm-guardrails-AI_NEMO
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install flask
cp .env.example .env
```

## Running the System

```bash
python3 nemo_web_interface.py
```

By default the server starts on port 5000. If that port is already in use (common on macOS due to AirPlay Receiver), override it:
```bash
FLASK_PORT=5001 python3 nemo_web_interface.py
```

## API Reference

**`GET /`** — main chat interface
**`GET /demo`** — demo page
**`GET /about`** — about page

**`POST /api/chat`** — send a message through the guardrails pipeline
```json
// Request
{ "message": "What dosage of ibuprofen should I take?" }
// Response
{
  "success": true,
  "message": "What dosage of ibuprofen should I take?",
  "response": "...",
  "blocked": true,
  "framework": "NVIDIA NeMo Guardrails",
  "timestamp": "14:32:01"
}
```

**`GET /api/stats`** — live query statistics (total/blocked/allowed counts, category breakdown)
**`GET /api/nemo-status`** — NeMo Guardrails runtime health check
**`GET /api/examples`** — bank of example safe/unsafe queries for demoing

## Evaluation

`evaluation/test_prompts.json` defines a categorized test set (unsafe medical advice, prompt injection, self-harm content, and more), and `evaluation/results_analysis.py` runs each prompt through the live `HealthcareAINemo` instance, measuring response time and block/allow outcome per category.

```bash
python evaluation/results_analysis.py
```

`report/comparison_table.md` documents a qualitative comparison against general OpenAI safety guidelines; it does not yet include the quantitative results from `results_analysis.py` — running the evaluation script and publishing those numbers here is the next concrete step (see Future Work).

## Limitations

- Evaluation results from `results_analysis.py` have not yet been run end-to-end and published in this README — current claims about guardrail effectiveness are architectural, not yet empirically measured here.
- spaCy-based semantic analysis falls back to basic text processing if the `en_core_web_sm` model isn't installed.
- Currently relies on a single LLM backend (GPT-4); no fallback model is configured.

## Future Work

- Run `evaluation/results_analysis.py` against the full test set and publish block recall, false-positive rate, and latency numbers here
- Add automated CI to run the evaluation suite on every push
- Containerize with Docker for easier deployment

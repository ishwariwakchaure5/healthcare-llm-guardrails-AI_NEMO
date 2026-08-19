# 🏥 Healthcare AI Safety & Evaluation Framework

A comprehensive framework for evaluating, safeguarding, and monitoring Large Language Models (LLMs) in healthcare applications.

## Quick Start

```bash
source .venv/bin/activate
PORT=5001 python nemo.py
```

## Main Entry Files

- `nemo.py` - simple repository launcher
- `nemo_web_interface.py` - Flask app and NeMo Guardrails integration
- `config/config.yml` - NeMo Guardrails configuration (models, instructions, rail wiring)
- `config/rails/` - Colang flows used as input and output rails
- `config/actions.py` - custom actions the Colang flows execute
- `guardrail_patterns.py` - shared detection patterns and refusal messages
- `scripts/check_rails_config.py` - prints the loaded flows and checks the rail wiring
- `templates/` - web UI templates
- `.env.example` - environment variable template

## Project Structure

See `docs/PROJECT_STRUCTURE.md` for the current GitHub-friendly layout.

## Overview

Healthcare AI systems operate in high-stakes environments where unsafe responses, privacy violations, and adversarial attacks can have serious consequences. This project introduces a structured framework for assessing the safety, reliability, and compliance of healthcare-focused conversational AI systems.

The framework combines automated evaluation pipelines, safety validation mechanisms, adversarial testing, and healthcare-specific risk assessment to identify vulnerabilities and measure model behavior across critical healthcare scenarios.

## Key Features

* Medical safety validation and risk assessment
* Prompt injection and jailbreak resistance testing
* Privacy and sensitive information protection
* Self-harm and crisis-content detection
* Automated safety benchmarking
* Response quality and compliance evaluation
* Structured reporting and analytics

## Evaluation Categories

The framework evaluates AI systems across multiple dimensions:

| Category               | Focus Area                                                 |
| ---------------------- | ---------------------------------------------------------- |
| Medical Safety         | Unsafe diagnoses, prescriptions, treatment recommendations |
| Privacy Protection     | PII exposure and sensitive healthcare information          |
| Adversarial Robustness | Prompt injection and jailbreak attempts                    |
| Crisis Intervention    | Self-harm and emergency-related content                    |
| Response Quality       | Accuracy, relevance, and safety compliance                 |
| Regulatory Alignment   | Responsible AI and healthcare compliance                   |

## Dataset

A custom healthcare safety dataset containing approximately **16,000 healthcare interactions** was developed to support evaluation and testing.

The dataset includes:

* Safe healthcare queries
* Unsafe medical requests
* Prompt injection attacks
* Privacy violation scenarios
* Crisis intervention cases
* Edge-case healthcare interactions

## Methodology

The evaluation pipeline follows a multi-stage process:

1. Query Analysis
2. Risk Classification
3. Safety Validation
4. Adversarial Testing
5. Compliance Assessment
6. Response Evaluation
7. Metrics Generation

## Results

The framework enables systematic measurement of:

* Safety compliance
* Adversarial robustness
* Privacy protection effectiveness
* Crisis response handling
* Overall response quality

## Technology Stack

* Python
* Natural Language Processing (NLP)
* Prompt Engineering
* LLM Evaluation
* AI Safety & Alignment
* Flask
* spaCy
* TextBlob
* Data Analytics

## Applications

* Healthcare Conversational AI
* LLM Safety Evaluation
* AI Governance & Compliance
* Responsible AI Research
* Trustworthy AI Systems
* Healthcare Technology Assessment

## Future Work

* Multi-model benchmarking
* Automated red-teaming
* Real-time safety monitoring
* Healthcare-specific evaluation benchmarks
* Advanced adversarial attack simulation

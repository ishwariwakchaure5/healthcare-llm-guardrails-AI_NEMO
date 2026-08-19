# Project Structure

This repository is organized around a single Flask application that wraps NVIDIA NeMo Guardrails for healthcare safety workflows.

## Core files

- `nemo.py` - Clean repository entrypoint for local launch and GitHub-friendly execution.
- `nemo_web_interface.py` - Main Flask app, NeMo Guardrails integration, request handling, and safety logic.
- `config/config.yml` - NeMo Guardrails configuration: models, instructions and the input/output rail wiring.
- `config/rails/` - Colang flows for healthcare, privacy, injection, and crisis handling. They live under `config/` because that is the directory `RailsConfig.from_path` loads.
- `config/actions.py` - custom actions executed by those flows.
- `guardrail_patterns.py` - the detection patterns and refusal texts shared by the rails and the offline fallback.
- `scripts/check_rails_config.py` - verification script: prints the registered flows and checks the rail wiring.
- `templates/` - HTML templates for the web UI.
- `.env.example` - Environment variable template for local setup.
- `requirements.txt` - Full dependency list.
- `requirements_simple.txt` - Smaller dependency set for lighter installs.

## Supporting folders

- `evaluation/` - Evaluation assets and experiments.
- `report/` - Output reports and summaries.
- `archive_variants/` - Archived code variants kept for reference.
- `docs/` - Documentation files like this one.

## Recommended runtime entrypoint

Use `nemo.py` for a simple start command:

```bash
source .venv/bin/activate
PORT=5001 python nemo.py
```

## Full LLM mode

Set one of these environment variables before starting the app:

- `OPENAI_API_KEY`
- `GEN_AI_KEY`

If neither is present, the app runs in rule-based safety mode.

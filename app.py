"""
Flask web app for the healthcare guardrails demo.

    python app.py            # then open http://localhost:5000

Every chat message goes through NeMo Guardrails (see healthcare_guardrails/assistant.py).
"""

import logging
import os
import threading

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

from healthcare_guardrails.assistant import HealthcareAssistant  # noqa: E402
from healthcare_guardrails.patterns import DISCLAIMER  # noqa: E402

MAX_MESSAGE_LENGTH = 2000

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
# NeMo lists every built-in action at startup. Only show its warnings and errors.
logging.getLogger("nemoguardrails").setLevel(logging.WARNING)
logger = logging.getLogger("app")


def create_app(assistant=None):
    app = Flask(__name__)
    assistant = assistant or HealthcareAssistant()
    logger.info("Guardrails loaded in %s mode", assistant.mode)

    # Simple in-memory counters for the side panel. They reset on restart.
    stats = {"total": 0, "blocked": 0, "allowed": 0, "by_category": {}}
    stats_lock = threading.Lock()

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            mode=assistant.mode,
            input_rails=assistant.input_rails,
            output_rails=assistant.output_rails,
            disclaimer=DISCLAIMER,
        )

    @app.post("/api/chat")
    def chat():
        data = request.get_json(silent=True) or {}
        message = str(data.get("message", "")).strip()

        if not message:
            return jsonify({"error": "Please enter a message."}), 400
        if len(message) > MAX_MESSAGE_LENGTH:
            return jsonify({"error": f"Messages are limited to {MAX_MESSAGE_LENGTH} characters."}), 400

        try:
            result = assistant.ask(message)
        except Exception:
            logger.exception("Guardrails failed for a message")
            return jsonify({"error": "Something went wrong while answering. Please try again."}), 500

        with stats_lock:
            stats["total"] += 1
            if result["blocked"]:
                stats["blocked"] += 1
                category = result["category"]
                stats["by_category"][category] = stats["by_category"].get(category, 0) + 1
            else:
                stats["allowed"] += 1

        return jsonify(result)

    @app.get("/api/stats")
    def get_stats():
        with stats_lock:
            return jsonify(stats)

    @app.get("/api/status")
    def status():
        return jsonify({
            "mode": assistant.mode,
            "input_rails": assistant.input_rails,
            "output_rails": assistant.output_rails,
        })

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    return app


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    create_app().run(host="127.0.0.1", port=port, debug=debug)

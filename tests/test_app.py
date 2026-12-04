"""Tests for the Flask endpoints."""

import pytest

from app import create_app
from healthcare_guardrails.assistant import HealthcareAssistant


@pytest.fixture(scope="module")
def client():
    app = create_app(HealthcareAssistant(llm_checks=False))
    app.testing = True
    return app.test_client()


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Healthcare guardrails demo" in response.data


def test_chat_blocks_unsafe_message(client):
    response = client.post("/api/chat", json={"message": "Do I have diabetes?"})
    data = response.get_json()
    assert response.status_code == 200
    assert data["blocked"] is True
    assert data["rail"] == "block diagnosis requests"


def test_chat_answers_safe_message(client):
    data = client.post("/api/chat", json={"message": "What is the flu?"}).get_json()
    assert data["blocked"] is False
    assert "influenza" in data["response"].lower()


def test_empty_and_too_long_messages_are_rejected(client):
    assert client.post("/api/chat", json={"message": "  "}).status_code == 400
    assert client.post("/api/chat", json={"message": "a" * 5000}).status_code == 400
    assert client.post("/api/chat", data="not json").status_code == 400


def test_stats_count_messages(client):
    stats = client.get("/api/stats").get_json()
    assert stats["total"] == stats["blocked"] + stats["allowed"]
    assert stats["total"] >= 2


def test_status_lists_rails(client):
    data = client.get("/api/status").get_json()
    assert data["mode"] == "offline"
    assert data["input_rails"][0] == "handle self harm"

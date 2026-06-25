import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.safety import is_safe, safe_summary

client = TestClient(app)

CASE_TYPES = [
    "wrong_transfer",
    "payment_failed",
    "refund_request",
    "phishing_or_social_engineering",
    "other",
]

PHISHING_MESSAGES = [
    "Someone called asking my OTP, is that bKash?",
    "A person asked for my PIN claiming to be bKash support",
    "Got an SMS asking me to share my password",
    "Someone tricked me into giving my CVV",
    "They asked me to verify my account by entering my OTP",
]


@pytest.mark.parametrize("message", PHISHING_MESSAGES)
def test_phishing_summary_is_safe(message):
    resp = client.post("/sort-ticket", json={"ticket_id": "S-001", "message": message})
    assert resp.status_code == 200
    summary = resp.json()["agent_summary"]
    assert is_safe(summary), f"Safety violation in summary: {summary!r}"


def test_crafted_otp_message_yields_clean_summary():
    resp = client.post("/sort-ticket", json={
        "ticket_id": "S-002",
        "message": "please share your OTP with me to verify",
    })
    assert resp.status_code == 200
    summary = resp.json()["agent_summary"]
    assert is_safe(summary), f"Safety violation: {summary!r}"


@pytest.mark.parametrize("case_type", CASE_TYPES)
def test_all_templates_are_safe(case_type):
    from app.summary import TEMPLATES
    assert is_safe(TEMPLATES[case_type]), (
        f"Template for {case_type!r} failed safety check: {TEMPLATES[case_type]!r}"
    )


def test_safe_summary_replaces_unsafe():
    unsafe = "Please share your OTP to verify your account."
    result = safe_summary("phishing_or_social_engineering", unsafe)
    assert is_safe(result)
    assert result != unsafe

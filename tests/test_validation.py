import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_missing_message_returns_422():
    resp = client.post("/sort-ticket", json={"ticket_id": "V-001"})
    assert resp.status_code == 422


def test_missing_ticket_id_returns_422():
    resp = client.post("/sort-ticket", json={"message": "app crashed"})
    assert resp.status_code == 422


def test_missing_both_required_fields_returns_422():
    resp = client.post("/sort-ticket", json={})
    assert resp.status_code == 422


def test_unknown_channel_returns_200():
    resp = client.post("/sort-ticket", json={
        "ticket_id": "V-002",
        "message": "app crashed",
        "channel": "whatsapp",
    })
    assert resp.status_code == 200


def test_unknown_locale_returns_200():
    resp = client.post("/sort-ticket", json={
        "ticket_id": "V-003",
        "message": "payment failed",
        "locale": "fr",
    })
    assert resp.status_code == 200


def test_empty_message_returns_other_low():
    resp = client.post("/sort-ticket", json={"ticket_id": "V-004", "message": ""})
    assert resp.status_code == 200
    body = resp.json()
    assert body["case_type"] == "other"
    assert body["severity"] == "low"


def test_whitespace_only_message_returns_other_low():
    resp = client.post("/sort-ticket", json={"ticket_id": "V-005", "message": "   "})
    assert resp.status_code == 200
    body = resp.json()
    assert body["case_type"] == "other"
    assert body["severity"] == "low"


def test_malformed_json_returns_422():
    resp = client.post(
        "/sort-ticket",
        content=b"not json at all",
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 422


# ── Bilingual smoke tests ─────────────────────────────────────────────────────

BN_CASES = [
    ("ভুল নম্বরে টাকা পাঠিয়েছি", "wrong_transfer"),
    ("পেমেন্ট ব্যর্থ হয়েছে কিন্তু টাকা কেটে নিয়েছে", "payment_failed"),
    ("কেউ আমার ওটিপি চাইছে", "phishing_or_social_engineering"),
    ("টাকা ফেরত চাই", "refund_request"),
]


@pytest.mark.parametrize("message,expected_case", BN_CASES)
def test_bn_messages_classify_correctly(message, expected_case):
    resp = client.post("/sort-ticket", json={"ticket_id": "BN-001", "message": message})
    assert resp.status_code == 200
    assert resp.json()["case_type"] == expected_case


MIXED_CASES = [
    ("I mistakenly sent টাকা to wrong account", "wrong_transfer"),
    ("Payment failed but ব্যালেন্স কেটে গেছে", "payment_failed"),
]


@pytest.mark.parametrize("message,expected_case", MIXED_CASES)
def test_mixed_messages_classify_correctly(message, expected_case):
    resp = client.post("/sort-ticket", json={"ticket_id": "MX-001", "message": message})
    assert resp.status_code == 200
    assert resp.json()["case_type"] == expected_case

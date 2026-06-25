from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

LEGAL_CASE_TYPES = {
    "wrong_transfer", "payment_failed", "refund_request",
    "phishing_or_social_engineering", "other",
}
LEGAL_SEVERITIES = {"low", "medium", "high", "critical"}
LEGAL_DEPARTMENTS = {"customer_support", "dispute_resolution", "payments_ops", "fraud_risk"}

SAMPLE_MESSAGES = [
    ("T-A", "I sent 3000 to wrong number"),
    ("T-B", "Payment failed but balance deducted"),
    ("T-C", "Someone called asking my OTP, is that bKash?"),
    ("T-D", "Please refund my last transaction, I changed my mind"),
    ("T-E", "App crashed when I opened it"),
]


def _call(ticket_id: str, message: str) -> dict:
    resp = client.post("/sort-ticket", json={"ticket_id": ticket_id, "message": message})
    assert resp.status_code == 200
    return resp.json()


def test_all_fields_present():
    body = _call("T-A", "I sent money to wrong number")
    required = {
        "ticket_id", "case_type", "severity", "department",
        "agent_summary", "human_review_required", "confidence",
    }
    assert required == set(body.keys())


def test_ticket_id_echoed():
    for tid, msg in SAMPLE_MESSAGES:
        body = _call(tid, msg)
        assert body["ticket_id"] == tid


def test_enums_are_legal():
    for tid, msg in SAMPLE_MESSAGES:
        body = _call(tid, msg)
        assert body["case_type"] in LEGAL_CASE_TYPES, body["case_type"]
        assert body["severity"] in LEGAL_SEVERITIES, body["severity"]
        assert body["department"] in LEGAL_DEPARTMENTS, body["department"]


def test_confidence_in_range():
    for tid, msg in SAMPLE_MESSAGES:
        body = _call(tid, msg)
        c = body["confidence"]
        assert isinstance(c, float), f"confidence is not float: {type(c)}"
        assert 0.0 <= c <= 1.0, f"confidence out of range: {c}"


def test_human_review_true_for_phishing():
    body = _call("T-C", "Someone called asking my OTP, is that bKash?")
    assert body["human_review_required"] is True


def test_human_review_is_bool():
    for tid, msg in SAMPLE_MESSAGES:
        body = _call(tid, msg)
        assert isinstance(body["human_review_required"], bool)

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

PUBLIC_CASES = [
    {
        "ticket_id": "T-001",
        "message": "I sent 3000 to wrong number",
        "expected_case_type": "wrong_transfer",
        "expected_severity": "high",
        "expected_department": "dispute_resolution",
        "expected_human_review": False,
    },
    {
        "ticket_id": "T-002",
        "message": "Payment failed but balance deducted",
        "expected_case_type": "payment_failed",
        "expected_severity": "high",
        "expected_department": "payments_ops",
        "expected_human_review": False,
    },
    {
        "ticket_id": "T-003",
        "message": "Someone called asking my OTP, is that bKash?",
        "expected_case_type": "phishing_or_social_engineering",
        "expected_severity": "critical",
        "expected_department": "fraud_risk",
        "expected_human_review": True,
    },
    {
        "ticket_id": "T-004",
        "message": "Please refund my last transaction, I changed my mind",
        "expected_case_type": "refund_request",
        "expected_severity": "low",
        "expected_department": "customer_support",
        "expected_human_review": False,
    },
    {
        "ticket_id": "T-005",
        "message": "App crashed when I opened it",
        "expected_case_type": "other",
        "expected_severity": "low",
        "expected_department": "customer_support",
        "expected_human_review": False,
    },
]


@pytest.mark.parametrize("case", PUBLIC_CASES, ids=[c["ticket_id"] for c in PUBLIC_CASES])
def test_public_case(case):
    resp = client.post("/sort-ticket", json={
        "ticket_id": case["ticket_id"],
        "message": case["message"],
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["case_type"] == case["expected_case_type"], (
        f"Expected case_type={case['expected_case_type']!r}, got {body['case_type']!r}"
    )
    assert body["severity"] == case["expected_severity"], (
        f"Expected severity={case['expected_severity']!r}, got {body['severity']!r}"
    )
    assert body["department"] == case["expected_department"], (
        f"Expected department={case['expected_department']!r}, got {body['department']!r}"
    )
    assert body["human_review_required"] == case["expected_human_review"]
    assert body["ticket_id"] == case["ticket_id"]

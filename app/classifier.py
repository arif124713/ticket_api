import unicodedata
import re
from app.keywords import COMPILED

MAX_LEN = 2000

_SEVERITY_DEFAULT: dict[str, str] = {
    "phishing_or_social_engineering": "critical",
    "wrong_transfer": "high",
    "payment_failed": "high",
    "refund_request": "low",
    "other": "low",
}

_DEPT_MAP: dict[tuple[str, str], str] = {
    ("phishing_or_social_engineering", "critical"): "fraud_risk",
    ("phishing_or_social_engineering", "high"):     "fraud_risk",
    ("phishing_or_social_engineering", "medium"):   "fraud_risk",
    ("phishing_or_social_engineering", "low"):      "fraud_risk",
    ("payment_failed",   "critical"): "payments_ops",
    ("payment_failed",   "high"):     "payments_ops",
    ("payment_failed",   "medium"):   "payments_ops",
    ("payment_failed",   "low"):      "payments_ops",
    ("wrong_transfer",   "critical"): "dispute_resolution",
    ("wrong_transfer",   "high"):     "dispute_resolution",
    ("wrong_transfer",   "medium"):   "dispute_resolution",
    ("wrong_transfer",   "low"):      "dispute_resolution",
    ("refund_request",   "critical"): "dispute_resolution",
    ("refund_request",   "high"):     "dispute_resolution",
    ("refund_request",   "medium"):   "dispute_resolution",
    ("refund_request",   "low"):      "customer_support",
    ("other",            "critical"): "customer_support",
    ("other",            "high"):     "customer_support",
    ("other",            "medium"):   "customer_support",
    ("other",            "low"):      "customer_support",
}

_SEVERITY_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}


def _normalize(text: str) -> str:
    text = text[:MAX_LEN]
    text = unicodedata.normalize("NFC", text)
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _count_hits(patterns: list, text: str) -> int:
    return sum(1 for p in patterns if p.search(text))


def classify(message: str) -> dict:
    normalized = _normalize(message)
    original = message

    # ── 1. case_type: priority-ordered ───────────────────────────────────────
    phishing_hits = (
        _count_hits(COMPILED["phishing_en"], normalized)
        + _count_hits(COMPILED["phishing_bn"], normalized)
    )
    wrong_hits = (
        _count_hits(COMPILED["wrong_transfer_en"], normalized)
        + _count_hits(COMPILED["wrong_transfer_bn"], normalized)
    )
    payment_hits = (
        _count_hits(COMPILED["payment_failed_en"], normalized)
        + _count_hits(COMPILED["payment_failed_bn"], normalized)
    )
    refund_hits = (
        _count_hits(COMPILED["refund_en"], normalized)
        + _count_hits(COMPILED["refund_bn"], normalized)
    )

    if phishing_hits > 0:
        case_type = "phishing_or_social_engineering"
        signal_count = phishing_hits
    elif wrong_hits > 0:
        case_type = "wrong_transfer"
        signal_count = wrong_hits
    elif payment_hits > 0:
        case_type = "payment_failed"
        signal_count = payment_hits
    elif refund_hits > 0:
        case_type = "refund_request"
        signal_count = refund_hits
    else:
        case_type = "other"
        signal_count = 0

    # ── 2. severity ───────────────────────────────────────────────────────────
    severity = _SEVERITY_DEFAULT[case_type]
    if case_type in ("refund_request", "other"):
        escalation_hits = _count_hits(COMPILED["escalation"], normalized)
        if escalation_hits > 0:
            current_rank = _SEVERITY_RANK[severity]
            severity = list(_SEVERITY_RANK.keys())[
                min(current_rank + 1, len(_SEVERITY_RANK) - 1)
            ]

    # ── 3. department ─────────────────────────────────────────────────────────
    department = _DEPT_MAP[(case_type, severity)]

    # ── 4. confidence ─────────────────────────────────────────────────────────
    if case_type == "other":
        confidence = 0.45
    elif signal_count == 1:
        confidence = 0.70
    else:
        confidence = 0.85

    if signal_count > 1:
        extra = min(signal_count - 1, 2)
        confidence = min(confidence + extra * 0.05, 0.95)

    if case_type == "phishing_or_social_engineering":
        hc_hits = (
            _count_hits(COMPILED["phishing_hc_en"], normalized)
            + _count_hits(COMPILED["phishing_hc_bn"], normalized)
        )
        if hc_hits > 0:
            confidence = max(confidence, 0.90)

    confidence = round(min(max(confidence, 0.0), 1.0), 2)

    # ── 5. human_review_required ──────────────────────────────────────────────
    human_review_required = (
        severity == "critical"
        or case_type == "phishing_or_social_engineering"
    )

    return {
        "case_type": case_type,
        "severity": severity,
        "department": department,
        "human_review_required": human_review_required,
        "confidence": confidence,
        "original_message": original,
    }

from app.keywords import AMOUNT_RE

TEMPLATES: dict[str, str] = {
    "wrong_transfer": (
        "Customer reports sending {amount} to an unintended recipient "
        "and requests help recovering it."
    ),
    "payment_failed": (
        "Customer reports a failed transaction with a possible balance deduction "
        "and needs payment support."
    ),
    "refund_request": (
        "Customer is requesting a refund for a recent transaction."
    ),
    "phishing_or_social_engineering": (
        "Customer reports a suspicious contact requesting sensitive credentials; "
        "possible social-engineering attempt."
    ),
    "other": (
        "Customer reports a general app or service issue that needs review."
    ),
}


def _extract_amount(text: str) -> str | None:
    m = AMOUNT_RE.search(text)
    if not m:
        return None
    digits = m.group(1)
    unit = (m.group(2) or "").strip()
    return f"{digits} {unit}".strip() if unit else digits


def build_summary(case_type: str, original_message: str) -> str:
    template = TEMPLATES[case_type]
    if "{amount}" in template:
        amount = _extract_amount(original_message)
        template = template.format(amount=amount if amount else "funds")
    return template

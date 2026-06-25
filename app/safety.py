from app.keywords import SAFETY_DENY_EN, SAFETY_DENY_BN
from app.summary import TEMPLATES


def is_safe(text: str) -> bool:
    return not (SAFETY_DENY_EN.search(text) or SAFETY_DENY_BN.search(text))


def safe_summary(case_type: str, summary: str) -> str:
    if is_safe(summary):
        return summary
    return TEMPLATES[case_type]

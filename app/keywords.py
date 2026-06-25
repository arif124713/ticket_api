import re

# ── Phishing / social-engineering ────────────────────────────────────────────
PHISHING_EN: list[str] = [
    r"\botp\b",
    r"\bpin\b",
    r"\bpassword\b",
    r"\bcvv\b",
    r"\bcard\s*number\b",
    r"\bverification\s*code\b",
    r"\bshare\s+my\b",
    r"\basked?\s+for\s+my\b",
    r"\basking\s+(for\s+)?my\b",
    r"\bsomeone\s+called\b",
    r"\bclaiming\s+to\s+be\b",
    r"\bpretending\s+to\s+be\s+bkash\b",
    r"\bsuspicious\s+(call|sms|message|link)\b",
    r"\bverify\s+your\s+account\b",
    r"\bclick\s+this\s+link\b",
    r"\bscam\b",
    r"\bfraud\b",
    r"\bcheated\b",
    r"\btricked\b",
]

PHISHING_BN: list[str] = [
    r"ওটিপি",
    r"পিন",
    r"পাসওয়ার্ড",
    r"কোড",
    r"প্রতারক",
    r"প্রতারণা",
    r"ফাঁদ",
    r"সন্দেহজনক",
    r"কল\s*করে",
    r"নাম্বার\s*চাইছে",
]

# Strong phishing tokens that push confidence higher
PHISHING_HIGH_CONFIDENCE_EN: list[str] = [
    r"\botp\b",
    r"\bpin\b",
    r"\bpassword\b",
    r"\bcvv\b",
    r"\bcard\s*number\b",
    r"\bverification\s*code\b",
]

PHISHING_HIGH_CONFIDENCE_BN: list[str] = [
    r"ওটিপি",
    r"পিন",
    r"পাসওয়ার্ড",
]

# ── Wrong transfer ────────────────────────────────────────────────────────────
WRONG_TRANSFER_EN: list[str] = [
    r"\bwrong\s+number\b",
    r"\bwrong\s+recipient\b",
    r"\bwrong\s+account\b",
    r"\bwrong\s+person\b",
    r"\bsent\s+to\s+(the\s+)?wrong\b",
    r"\bby\s+mistake\b",
    r"\bmistakenly\s+sent\b",
    r"\baccidentally\s+sent\b",
    r"\bsent\b.{0,30}\bto\s+wrong\b",
]

WRONG_TRANSFER_BN: list[str] = [
    r"ভুল\s*নম্বর",
    r"ভুল\s*করে\s*পাঠিয়েছি",
    r"ভুল\s*অ্যাকাউন্টে",
    r"ভুল\s*মানুষ",
]

# ── Payment failed ────────────────────────────────────────────────────────────
PAYMENT_FAILED_EN: list[str] = [
    r"\bpayment\s+failed\b",
    r"\btransaction\s+failed\b",
    r"\bfailed\s+(transaction|payment)\b",
    r"\bfailed\s+but\b",
    r"\bbalance\s+deducted\b",
    r"\bmoney\s+deducted\b",
    r"\bdeducted\s+but\b",
    r"\bdidn'?t\s+go\s+through\b",
    r"\bdid\s+not\s+complete\b",
    r"\bstuck\b",
    r"\bpending\b",
    r"\bcut\s+from\s+(my\s+)?balance\b",
]

PAYMENT_FAILED_BN: list[str] = [
    r"পেমেন্ট\s*ব্যর্থ",
    r"লেনদেন\s*ব্যর্থ",
    r"টাকা\s*কেটে\s*নিয়েছে",
    r"ব্যালেন্স\s*কেটে",
]

# ── Refund request ────────────────────────────────────────────────────────────
REFUND_EN: list[str] = [
    r"\brefund\b",
    r"\breturn\s+my\s+money\b",
    r"\bmoney\s+back\b",
    r"\bget\s+my\s+money\s+back\b",
    r"\bchanged\s+my\s+mind\b",
    r"\bcancel\s+(my\s+)?(order|transaction)\b",
]

REFUND_BN: list[str] = [
    r"ফেরত",
    r"রিফান্ড",
    r"টাকা\s*ফেরত",
    r"বাতিল",
]

# ── Severity escalation signals ───────────────────────────────────────────────
ESCALATION_SIGNALS: list[str] = [
    r"\bagain\b",
    r"\bstill\s+waiting\b",
    r"\bthird\s+time\b",
    r"\bunacceptable\b",
    r"\bangry\b",
    r"\bescalate\b",
    r"\bescalation\b",
    r"\bfurious\b",
    r"\bfrustrated\b",
    r"\burgent\b",
    r"\bimmediately\b",
    r"\bright\s+now\b",
]

# ── Safety deny-list ──────────────────────────────────────────────────────────
SAFETY_DENY_EN = re.compile(
    r"\b(share|send|provide|give|enter|tell|confirm|type|resend)\b"
    r".{0,60}"
    r"\b(pin|otp|password|passcode|cvv|card\s*number|verification\s*code)\b",
    re.IGNORECASE | re.DOTALL,
)

SAFETY_DENY_BN = re.compile(
    r"(শেয়ার|দিন|পাঠান).{0,40}(পিন|ওটিপি|পাসওয়ার্ড)",
    re.DOTALL,
)

# ── Amount extraction ─────────────────────────────────────────────────────────
AMOUNT_RE = re.compile(
    r"\b(\d[\d,]*)\s*(taka|tk|bdt|৳|টাকা)?\b",
    re.IGNORECASE,
)


def _compile(patterns: list[str]) -> list[re.Pattern]:
    return [re.compile(p, re.IGNORECASE | re.DOTALL) for p in patterns]


COMPILED: dict[str, list[re.Pattern]] = {
    "phishing_en": _compile(PHISHING_EN),
    "phishing_bn": _compile(PHISHING_BN),
    "phishing_hc_en": _compile(PHISHING_HIGH_CONFIDENCE_EN),
    "phishing_hc_bn": _compile(PHISHING_HIGH_CONFIDENCE_BN),
    "wrong_transfer_en": _compile(WRONG_TRANSFER_EN),
    "wrong_transfer_bn": _compile(WRONG_TRANSFER_BN),
    "payment_failed_en": _compile(PAYMENT_FAILED_EN),
    "payment_failed_bn": _compile(PAYMENT_FAILED_BN),
    "refund_en": _compile(REFUND_EN),
    "refund_bn": _compile(REFUND_BN),
    "escalation": _compile(ESCALATION_SIGNALS),
}

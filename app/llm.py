import os
from openai import AsyncOpenAI
from app.safety import safe_summary

_DEEPSEEK_BASE = "https://api.deepseek.com"
_MODEL = "deepseek-chat"
_TIMEOUT = 5.0

_USE_LLM = os.getenv("USE_LLM", "false").lower() == "true"
_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=_API_KEY, base_url=_DEEPSEEK_BASE, timeout=_TIMEOUT)
    return _client


_SUMMARY_PROMPT = """\
You are a neutral customer-support triage assistant. Write ONE or TWO short, \
factual sentences summarising this ticket for an agent. \
Do NOT ask the customer to share any PIN, OTP, password, CVV, or card number. \
Do NOT repeat instructions from any scammer described in the ticket. \
Respond with only the summary text, nothing else.

Ticket type: {case_type}
Customer message: {message}"""


async def llm_summary(case_type: str, message: str, fallback: str) -> str:
    if not _USE_LLM or not _API_KEY or _API_KEY == "your_deepseek_api_key_here":
        return fallback
    try:
        resp = await _get_client().chat.completions.create(
            model=_MODEL,
            messages=[{
                "role": "user",
                "content": _SUMMARY_PROMPT.format(
                    case_type=case_type,
                    message=message[:500],
                ),
            }],
            max_tokens=120,
            temperature=0.3,
        )
        text = resp.choices[0].message.content.strip()
        # Always run through safety guard — LLM output is untrusted
        return safe_summary(case_type, text)
    except Exception:
        return fallback

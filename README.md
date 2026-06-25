---
title: QueueStorm
emoji: 🎫
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# QueueStorm

CRM Ticket Triage Service — SUST CSE Carnival 2026 (Mock Preliminary)

Stateless HTTP classification microservice. Ingests one support ticket, returns case type, severity, department, agent summary, human-review flag, and confidence score.

---

## Endpoints

| Method | Path           | Description                  |
|--------|----------------|------------------------------|
| GET    | `/health`      | Liveness probe → `{"status":"ok"}` |
| POST   | `/sort-ticket` | Classify a ticket            |

### POST /sort-ticket

**Request**
```json
{
  "ticket_id": "T-001",
  "message": "I sent 3000 to wrong number",
  "channel": "app",
  "locale": "en"
}
```
`channel` and `locale` are optional and not strictly validated.

**Response**
```json
{
  "ticket_id": "T-001",
  "case_type": "wrong_transfer",
  "severity": "high",
  "department": "dispute_resolution",
  "agent_summary": "Customer reports sending 3000 to an unintended recipient and requests help recovering it.",
  "human_review_required": false,
  "confidence": 0.85
}
```

---

## Runbook

### Prerequisites
- Python 3.11+ **or** Docker

### Local run (no Docker)

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Local run (Docker)

```bash
docker build -t queuestorm .
docker run -p 8000:8000 queuestorm
```

### Smoke test

```bash
curl localhost:8000/health

curl -X POST localhost:8000/sort-ticket \
  -H "Content-Type: application/json" \
  -d '{"ticket_id":"T-001","message":"I sent 3000 to wrong number"}'
```

### Run tests

```bash
pytest tests/
```

---

## Environment variables

| Variable        | Default | Description                                  |
|-----------------|---------|----------------------------------------------|
| `PORT`          | `8000`  | Port the server listens on                   |
| `USE_LLM`       | —       | Set `true` to enable DeepSeek LLM for richer summaries |
| `DEEPSEEK_API_KEY` | —    | Required only if `USE_LLM=true`              |

See `.env.example`. **Never commit `.env` to the repo.**

---

## Cloud deploy (Railway)

1. Push repo to GitHub (no `.env` or secrets).
2. Create a new Railway project → **Deploy from GitHub repo**.
3. Set **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Set **Health Check Path**: `/health`
5. Railway auto-generates a public HTTPS URL.
6. Warm the instance before submitting: `curl https://<your-url>/health`

**Cold-start note:** Railway keeps instances warm. If using Render free tier, the first request after idle can take 20-50 s — warm it manually right before submitting.

---

## Classification logic

Rules-based, no ML, no LLM. Priority order (first match wins):

1. `phishing_or_social_engineering` → `fraud_risk`
2. `wrong_transfer` → `dispute_resolution`
3. `payment_failed` → `payments_ops`
4. `refund_request` → `customer_support` (or `dispute_resolution` if contested)
5. `other` → `customer_support`

Supports English and Bengali (বাংলা) messages.

---

## Known issues / open decisions

- **Phishing-vs-money collision**: a message containing both phishing and wrong-transfer signals routes to `phishing_or_social_engineering` (fraud_risk owns it — deliberate choice).
- **LLM**: DeepSeek API (`deepseek-chat`) is used when `USE_LLM=true` to generate richer `agent_summary` text. Falls back to rule-based templates if the API is unreachable or times out.

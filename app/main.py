from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from app.models import TicketRequest, TicketResponse
from app.classifier import classify
from app.summary import build_summary
from app.safety import safe_summary
from app.llm import llm_summary

app = FastAPI(title="QueueStorm", version="1.0.0")


@app.get("/")
async def root():
    return {
        "service": "QueueStorm",
        "description": "CRM Ticket Triage Service",
        "version": "1.0.0",
        "endpoints": {
            "health": "GET /health",
            "classify": "POST /sort-ticket",
            "docs": "GET /docs",
        },
        "status": "running",
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/sort-ticket", response_model=TicketResponse)
async def sort_ticket(req: TicketRequest) -> TicketResponse:
    result = classify(req.message)

    rule_summary = build_summary(result["case_type"], result["original_message"])
    rule_summary = safe_summary(result["case_type"], rule_summary)

    # Awaited — DeepSeek call is non-blocking; other requests run concurrently
    agent_summary = await llm_summary(
        result["case_type"], result["original_message"], rule_summary
    )

    return TicketResponse(
        ticket_id=req.ticket_id,
        case_type=result["case_type"],
        severity=result["severity"],
        department=result["department"],
        agent_summary=agent_summary,
        human_review_required=result["human_review_required"],
        confidence=result["confidence"],
    )

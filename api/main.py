"""FastAPI backend for the Enterprise Healthcare CSR Assistant."""

import logging
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from orchestrator.workflow_orchestrator import WorkflowOrchestrator


app = FastAPI(title="Enterprise Healthcare CSR Assistant API", version="1.0.0")
orchestrator = WorkflowOrchestrator()
logger = logging.getLogger(__name__)


class QuestionRequest(BaseModel):
    """Request model for CSR questions."""

    member_id: Optional[str] = None
    date_of_birth: Optional[str] = None
    question: str
    date_of_service: Optional[str] = None
    csr_id: Optional[str] = None
    supervisor_id: Optional[str] = None


class QuestionResponse(BaseModel):
    """Response model for assistant output."""

    run_id: int
    intent: str
    response: Dict[str, Any]
    human_review_needed: bool
    csr_ready: str


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    message: str


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Return API health."""
    return HealthResponse(
        status="healthy",
        message="CSR Assistant API is running",
    )


@app.post("/question", response_model=QuestionResponse)
async def process_question(request: QuestionRequest) -> QuestionResponse:
    """Process a CSR question and route it to the correct workflow."""
    try:
        result = orchestrator.process_question(
            member_id=request.member_id,
            date_of_birth=request.date_of_birth,
            question=request.question,
            date_of_service=request.date_of_service,
            csr_id=request.csr_id,
            supervisor_id=request.supervisor_id,
        )
        return QuestionResponse(**result)
    except Exception as exc:
        logger.exception("Question processing failed")
        raise HTTPException(
            status_code=500,
            detail="Question processing failed",
        ) from exc


@app.get("/intent-classifier/{question}")
async def classify_intent(question: str) -> Dict[str, str]:
    """Classify user intent for a question."""
    return {"question": question, "intent": orchestrator.classifier.classify(question)}


@app.get("/human-review-queue")
async def get_human_review_queue() -> Dict[str, Any]:
    """Get pending human review cases."""
    queue = orchestrator.persistence_service.get_human_review_queue()
    return {"pending_cases": len(queue), "cases": queue}


@app.get("/")
async def root() -> Dict[str, Any]:
    """Return API endpoint metadata."""
    return {
        "message": "Enterprise Healthcare CSR Assistant API",
        "endpoints": {
            "health": "/health",
            "process_question": "/question (POST)",
            "classify_intent": "/intent-classifier/{question}",
            "human_review_queue": "/human-review-queue",
            "docs": "/docs",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
API routes for CodeFlow Agent.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["agent"])


class QuestionRequest(BaseModel):
    """Request model for questions."""
    question: str
    mode: Optional[str] = "simple"


class AnswerResponse(BaseModel):
    """Response model for answers."""
    question: str
    answer: str
    sources: list = []
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    agent_initialized: bool
    message: str


# Global agent instance (set by app initialization)
_agent_instance = None


def set_agent_instance(agent):
    """Set the global agent instance."""
    global _agent_instance
    _agent_instance = agent


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    agent_ready = _agent_instance is not None

    return HealthResponse(
        status="healthy" if agent_ready else "degraded",
        agent_initialized=agent_ready,
        message="CodeFlow Agent is ready" if agent_ready else "Agent initializing..."
    )


@router.post("/answer", response_model=AnswerResponse)
async def answer_question(request: QuestionRequest):
    """
    Answer a question about CodeFlow.

    - **question**: The question about CodeFlow
    - **mode**: "simple" for fast answers or "react" for reasoning
    """
    if not _agent_instance:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    if not request.question or len(request.question.strip()) == 0:
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        response = _agent_instance.answer_question(request.question)

        if response.get("error"):
            raise HTTPException(status_code=500, detail=response["error"])

        return AnswerResponse(
            question=request.question,
            answer=response.get("answer", ""),
            sources=response.get("sources", []),
            error=response.get("error")
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/answer", response_model=AnswerResponse)
async def answer_question_get(question: str = Query(..., min_length=1)):
    """
    Answer a question about CodeFlow (GET endpoint).

    - **question**: The question about CodeFlow
    """
    request = QuestionRequest(question=question)
    return await answer_question(request)


@router.get("/info")
async def get_info():
    """Get information about the agent."""
    if not _agent_instance:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    return {
        "name": "CodeFlow Agent",
        "version": "1.0.0",
        "description": "Intelligent assistant for CodeFlow documentation",
        "mode": _agent_instance.mode,
        "endpoints": {
            "GET /api/health": "Health check",
            "POST /api/answer": "Answer a question",
            "GET /api/answer?question=...": "Answer a question (GET)",
            "GET /api/info": "Get agent information"
        }
    }

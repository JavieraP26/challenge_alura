"""
FastAPI application for CodeFlow Agent.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .routes import router, set_agent_instance
from ..agent import CodeFlowAgentOrchestrator

# Create FastAPI app
app = FastAPI(
    title="CodeFlow Agent API",
    description="Intelligent assistant for CodeFlow documentation",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

# Add CORS middleware (allow all origins for demo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)


@app.on_event("startup")
async def startup_event():
    """Initialize agent on startup."""
    print("\n🚀 Starting CodeFlow Agent API...")
    orchestrator = CodeFlowAgentOrchestrator(mode="simple")

    if orchestrator.initialize():
        set_agent_instance(orchestrator)
        print("✅ Agent initialized successfully")
    else:
        print("⚠️  Agent initialization failed - API will return 503 errors")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to CodeFlow Agent API",
        "docs": "/api/docs",
        "health": "/api/health",
        "endpoints": {
            "POST /api/answer": "Answer a question",
            "GET /api/health": "Health check",
            "GET /api/info": "Get info",
        }
    }


@app.get("/api")
async def api_root():
    """API root endpoint."""
    return {
        "name": "CodeFlow Agent API",
        "version": "1.0.0",
        "description": "Intelligent assistant for CodeFlow documentation",
        "docs": "/api/docs",
        "endpoints": {
            "POST /api/answer": "Answer a question about CodeFlow",
            "GET /api/answer?question=...": "Answer a question (GET)",
            "GET /api/health": "Health check",
            "GET /api/info": "Get agent information",
        }
    }


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

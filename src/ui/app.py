"""
FastAPI backend for the Centum Intelligence Agent.
Run with: uvicorn src.ui.app:app --reload --port 8000
"""
from __future__ import annotations
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from src.config.settings import ALLOWED_ORIGINS, DATA_DIR
from src.agent.planner import run_planner
from src.agent.manager import run_manager
from src.memory.store import (
    init_db, get_or_create_user, new_session,
    save_message, get_history, get_user_context, update_user_context,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Centum Intelligence API",
    description="Agentic AI research assistant for Centum Investments PLC",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the static frontend if it exists
_static = Path(__file__).parent / "static"
if _static.exists():
    app.mount("/static", StaticFiles(directory=str(_static)), name="static")

init_db()


# ── Request / Response models ─────────────────────────────────────────────
class QueryRequest(BaseModel):
    query:      str
    user_id:    str = "default_user"
    session_id: str | None = None
    user_name:  str = "analyst"


class QueryResponse(BaseModel):
    answer:     str
    tool_used:  str
    sources:    list[str]
    session_id: str


class IngestRequest(BaseModel):
    docs_path: str | None = None


# ── Routes ────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    static_index = Path(__file__).parent / "static" / "index.html"
    if static_index.exists():
        return FileResponse(str(static_index))
    return {"status": "Centum Intelligence API running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok", "agent": "online"}


@app.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    """Main endpoint — receives a question, runs the agent, returns the answer."""
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    # User + session setup
    get_or_create_user(req.user_id, req.user_name)
    session_id = req.session_id or new_session(req.user_id)

    # Load memory
    user_ctx = get_user_context(req.user_id)
    history  = get_history(session_id, limit=8)

    # Save user message
    save_message(session_id, req.user_id, "user", req.query)

    try:
        # Run planner → manager pipeline
        planner_out = run_planner(
            query=req.query,
            user_context=user_ctx,
            chat_history=history,
        )
        final_answer = run_manager(
            original_query=req.query,
            planner_output=planner_out,
            user_context=user_ctx,
        )

        # Persist to memory
        save_message(
            session_id, req.user_id, "assistant",
            final_answer, planner_out.get("tool_used", ""),
        )

        # Auto-update user context if they mention their role/focus
        if any(kw in req.query.lower() for kw in
               ["i am", "i'm", "my focus", "remember", "i work"]):
            update_user_context(req.user_id, req.query)

        return QueryResponse(
            answer=final_answer,
            tool_used=planner_out.get("tool_used", "none"),
            sources=planner_out.get("sources", []),
            session_id=session_id,
        )

    except Exception as e:
        logger.error(f"Query pipeline error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest")
async def ingest(req: IngestRequest):
    """Trigger document ingestion — run once after adding PDFs to /docs."""
    from src.agent.tools.rag_tool import ingest_documents
    docs_path = Path(req.docs_path) if req.docs_path else None
    try:
        count = ingest_documents(docs_path) if docs_path else ingest_documents()
        return {"status": "success", "chunks_indexed": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions/{user_id}")
def get_sessions(user_id: str):
    """Get recent message history for a user."""
    from src.memory.store import db
    with db() as conn:
        sessions = conn.execute(
            "SELECT * FROM sessions WHERE user_id = ? ORDER BY started DESC LIMIT 20",
            (user_id,),
        ).fetchall()
    return [dict(s) for s in sessions]


@app.get("/history/{session_id}")
def get_session_history(session_id: str):
    return get_history(session_id, limit=50)

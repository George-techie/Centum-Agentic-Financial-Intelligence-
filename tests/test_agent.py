"""
Basic agent tests — run with: pytest tests/
"""
import pytest
from unittest.mock import patch, MagicMock


def test_memory_store():
    """Memory DB creates users and sessions correctly."""
    from src.memory.store import init_db, get_or_create_user, new_session, save_message, get_history
    init_db()
    user = get_or_create_user("test_user_001", "Test Analyst")
    assert user["user_id"] == "test_user_001"

    session_id = new_session("test_user_001")
    assert len(session_id) == 36   # UUID format

    save_message(session_id, "test_user_001", "user", "What is Centum 5.0?")
    history = get_history(session_id)
    assert len(history) == 1
    assert history[0]["role"] == "user"


def test_rag_search_no_db():
    """RAG search returns graceful message when ChromaDB is empty."""
    from src.agent.tools.rag_tool import rag_search
    result = rag_search("Centum 5.0 strategy")
    assert isinstance(result, str)


def test_sql_no_db():
    """SQL tool returns error message when DB doesn't exist yet."""
    from src.agent.tools.sql_tool import sql_query
    result = sql_query("What is the total revenue?")
    assert isinstance(result, str)


@patch("src.agent.planner.run_planner")
@patch("src.agent.manager.run_manager")
def test_api_query_endpoint(mock_manager, mock_planner, tmp_path):
    """FastAPI /query endpoint returns expected shape."""
    mock_planner.return_value = {
        "answer": "Centum reduced debt by 43%",
        "tool_used": "sql_tool",
        "sources": ["centum_financials.db"],
    }
    mock_manager.return_value = "Centum reduced debt significantly over FY2022-FY2025."

    from fastapi.testclient import TestClient
    from src.ui.app import app
    client = TestClient(app)

    resp = client.post("/query", json={
        "query": "Has Centum reduced its debt?",
        "user_id": "test_api_user",
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "answer" in body
    assert "tool_used" in body
    assert "session_id" in body

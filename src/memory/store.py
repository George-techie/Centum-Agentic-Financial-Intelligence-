"""
Memory Store — SQLite-backed persistent memory across sessions
Tracks users, sessions, and full message history.
"""
from __future__ import annotations
import sqlite3
import uuid
from datetime import datetime
from contextlib import contextmanager
from src.config.settings import MEMORY_DB


# ── DB setup ──────────────────────────────────────────────────────────────
def init_db():
    MEMORY_DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(MEMORY_DB) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id   TEXT PRIMARY KEY,
                name      TEXT,
                context   TEXT,
                created   TEXT
            );
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                user_id    TEXT,
                started    TEXT,
                summary    TEXT
            );
            CREATE TABLE IF NOT EXISTS messages (
                msg_id     TEXT PRIMARY KEY,
                session_id TEXT,
                user_id    TEXT,
                role       TEXT,
                content    TEXT,
                tool_used  TEXT,
                timestamp  TEXT
            );
        """)


@contextmanager
def db():
    conn = sqlite3.connect(MEMORY_DB)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


# ── User ops ──────────────────────────────────────────────────────────────
def get_or_create_user(user_id: str, name: str = "analyst") -> dict:
    init_db()
    with db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        if row:
            return dict(row)
        conn.execute(
            "INSERT INTO users VALUES (?,?,?,?)",
            (user_id, name, "", datetime.utcnow().isoformat()),
        )
        return {"user_id": user_id, "name": name, "context": ""}


def update_user_context(user_id: str, context: str):
    with db() as conn:
        conn.execute(
            "UPDATE users SET context = ? WHERE user_id = ?",
            (context, user_id),
        )


# ── Session ops ───────────────────────────────────────────────────────────
def new_session(user_id: str) -> str:
    session_id = str(uuid.uuid4())
    with db() as conn:
        conn.execute(
            "INSERT INTO sessions VALUES (?,?,?,?)",
            (session_id, user_id, datetime.utcnow().isoformat(), ""),
        )
    return session_id


# ── Message ops ───────────────────────────────────────────────────────────
def save_message(session_id: str, user_id: str, role: str,
                 content: str, tool_used: str = "") -> str:
    msg_id = str(uuid.uuid4())
    with db() as conn:
        conn.execute(
            "INSERT INTO messages VALUES (?,?,?,?,?,?,?)",
            (msg_id, session_id, user_id, role, content,
             tool_used, datetime.utcnow().isoformat()),
        )
    return msg_id


def get_history(session_id: str, limit: int = 10) -> list[dict]:
    with db() as conn:
        rows = conn.execute(
            """SELECT role, content FROM messages
               WHERE session_id = ?
               ORDER BY timestamp DESC LIMIT ?""",
            (session_id, limit),
        ).fetchall()
    return [dict(r) for r in reversed(rows)]


def get_user_context(user_id: str) -> str:
    with db() as conn:
        row = conn.execute(
            "SELECT context FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
    return row["context"] if row else ""

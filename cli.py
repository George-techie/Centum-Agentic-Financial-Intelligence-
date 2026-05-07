"""
CLI interface for the Centum Intelligence Agent.
Run with: python cli.py

This is your notebook replacement — real engineering from the terminal.
"""
from __future__ import annotations
import sys
import uuid
import argparse
import logging

logging.basicConfig(level=logging.WARNING)  # suppress noisy logs in CLI

from src.memory.store import (
    init_db, get_or_create_user, new_session,
    save_message, get_history, get_user_context,
)
from src.agent.planner import run_planner
from src.agent.manager import run_manager

BANNER = """
╔══════════════════════════════════════════════════════════╗
║        CENTUM INTELLIGENCE AGENT  ·  Terminal CLI        ║
║    Groq llama-3.3-70b  ·  ChromaDB  ·  SQLite  ·  Tavily ║
╚══════════════════════════════════════════════════════════╝
Type your question and press Enter. Commands:
  /quit       — exit
  /history    — show this session's messages
  /context    — show your stored user context
  /ingest     — re-index PDFs from /docs
"""


def run_cli(user_id: str = "cli_user", user_name: str = "analyst"):
    init_db()
    get_or_create_user(user_id, user_name)
    session_id = new_session(user_id)

    print(BANNER)
    print(f"Session: {session_id[:8]}...  User: {user_name}\n")

    while True:
        try:
            query = input("You › ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            break

        if not query:
            continue

        # ── Commands ──────────────────────────────────────────────────
        if query == "/quit":
            print("Goodbye.")
            break

        elif query == "/history":
            msgs = get_history(session_id, limit=20)
            print("\n── Session History ──")
            for m in msgs:
                role = "You" if m["role"] == "user" else "Agent"
                print(f"{role}: {m['content'][:200]}")
            print()
            continue

        elif query == "/context":
            ctx = get_user_context(user_id)
            print(f"\nUser context: {ctx or 'None stored yet'}\n")
            continue

        elif query == "/ingest":
            print("Indexing PDFs from /docs …")
            from src.agent.tools.rag_tool import ingest_documents
            n = ingest_documents()
            print(f"Done — {n} chunks indexed.\n")
            continue

        # ── Agent pipeline ────────────────────────────────────────────
        save_message(session_id, user_id, "user", query)
        print("\nAgent › thinking…", end="\r")

        try:
            user_ctx    = get_user_context(user_id)
            history     = get_history(session_id, limit=8)
            planner_out = run_planner(query, user_ctx, history)

            print(f"         [tool: {planner_out['tool_used']}]           ")

            final = run_manager(query, planner_out, user_ctx)
            save_message(session_id, user_id, "assistant", final,
                         planner_out.get("tool_used", ""))

            print(f"\nAgent › {final}")

            if planner_out["sources"]:
                print("\nSources:")
                for s in planner_out["sources"]:
                    print(f"  · {s}")
            print()

        except Exception as e:
            print(f"\n[Error] {e}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Centum Intelligence CLI")
    parser.add_argument("--user",  default="cli_user",  help="User ID")
    parser.add_argument("--name",  default="analyst",   help="Display name")
    args = parser.parse_args()
    run_cli(user_id=args.user, user_name=args.name)

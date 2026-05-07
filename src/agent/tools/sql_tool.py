"""
SQL Tool — structured financial data queries against SQLite
Loads Centum.xlsx into SQLite on first run, then answers numerical queries.
"""
from __future__ import annotations
import sqlite3
import logging
import textwrap
from pathlib import Path

import pandas as pd
from langchain_core.tools import Tool
from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent

from src.config.settings import DB_PATH, GROQ_API_KEY, GROQ_MODEL, TEMPERATURE

logger = logging.getLogger(__name__)


# ── Load Excel → SQLite (run once) ────────────────────────────────────────
def load_excel_to_sqlite(xlsx_path: Path, db_path: Path = DB_PATH) -> list[str]:
    """
    Read all sheets from Centum.xlsx and write each as a table in SQLite.
    Returns list of table names created.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    xf     = pd.ExcelFile(xlsx_path)
    tables = []

    with sqlite3.connect(db_path) as conn:
        for sheet in xf.sheet_names:
            try:
                df = pd.read_excel(xlsx_path, sheet_name=sheet)
                # Sanitise column names
                df.columns = (
                    df.columns.astype(str)
                    .str.strip()
                    .str.lower()
                    .str.replace(r"[^a-z0-9_]", "_", regex=True)
                )
                tbl = sheet.lower().replace(" ", "_").replace("-", "_")
                df.to_sql(tbl, conn, if_exists="replace", index=False)
                tables.append(tbl)
                logger.info(f"Loaded sheet '{sheet}' → table '{tbl}' ({len(df)} rows)")
            except Exception as e:
                logger.error(f"Failed to load sheet '{sheet}': {e}")

    return tables


# ── Direct SQL helper (for simple known queries) ───────────────────────────
def run_sql(query: str) -> str:
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(query)
            rows   = cursor.fetchall()
            cols   = [d[0] for d in cursor.description] if cursor.description else []
            if not rows:
                return "Query returned no results."
            header = " | ".join(cols)
            lines  = [header, "-" * len(header)]
            for row in rows[:50]:     # cap at 50 rows
                lines.append(" | ".join(str(v) for v in row))
            return "\n".join(lines)
    except Exception as e:
        return f"SQL error: {e}"


# ── LLM-powered SQL agent ──────────────────────────────────────────────────
def get_sql_agent():
    db  = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=TEMPERATURE,
    )
    return create_sql_agent(llm=llm, db=db, verbose=False, max_iterations=5)


def sql_query(question: str) -> str:
    """Answer financial questions by querying the SQLite database."""
    try:
        agent  = get_sql_agent()
        result = agent.invoke({"input": question})
        return result.get("output", str(result))
    except Exception as e:
        logger.error(f"SQL agent error: {e}")
        # Fallback: list available tables so the planner knows what exists
        try:
            tables = run_sql("SELECT name FROM sqlite_master WHERE type='table'")
            return f"SQL agent error: {e}\n\nAvailable tables:\n{tables}"
        except Exception:
            return f"SQL query failed: {e}"


# ── LangChain Tool wrapper ─────────────────────────────────────────────────
sql_tool = Tool(
    name="sql_tool",
    func=sql_query,
    description=(
        "Query Centum's structured financial database. Use for precise numerical "
        "questions: revenue, profit, NAV, debt levels, borrowings, dividends, "
        "unit sales, ratios, year-on-year comparisons. "
        "Input: a natural language financial question."
    ),
)

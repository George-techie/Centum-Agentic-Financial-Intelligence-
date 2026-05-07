"""
setup.py — run this once to initialise everything.

  python setup.py

What it does:
  1. Creates all required directories
  2. Checks your .env for required keys
  3. Loads Centum.xlsx into SQLite
  4. Ingests all PDFs from /docs into ChromaDB
"""
from __future__ import annotations
import sys
from pathlib import Path

BASE = Path(__file__).parent

def check_env():
    from dotenv import load_dotenv
    import os
    load_dotenv()
    missing = []
    if not os.getenv("GROQ_API_KEY"):
        missing.append("GROQ_API_KEY")
    if not os.getenv("TAVILY_API_KEY"):
        missing.append("TAVILY_API_KEY")
    if missing:
        print(f"[ERROR] Missing in .env: {', '.join(missing)}")
        print("  Get Groq key free at: https://console.groq.com")
        print("  Get Tavily key free at: https://app.tavily.com")
        sys.exit(1)
    print("[OK] API keys found")


def make_dirs():
    for d in ["data", "docs", "data/chroma_db"]:
        (BASE / d).mkdir(parents=True, exist_ok=True)
    print("[OK] Directories ready")


def load_excel():
    xlsx = BASE / "Centum.xlsx"
    if not xlsx.exists():
        print("[SKIP] Centum.xlsx not found in project root — copy it here")
        return
    from src.agent.tools.sql_tool import load_excel_to_sqlite
    tables = load_excel_to_sqlite(xlsx)
    print(f"[OK] SQLite loaded — tables: {tables}")


def ingest_pdfs():
    docs = BASE / "docs"
    pdfs = list(docs.glob("*.pdf"))
    if not pdfs:
        print("[SKIP] No PDFs in /docs — copy your Centum reports there")
        return
    print(f"[..] Indexing {len(pdfs)} PDFs (first run downloads embedding model ~90MB) …")
    from src.agent.tools.rag_tool import ingest_documents
    n = ingest_documents(docs)
    print(f"[OK] ChromaDB — {n} chunks indexed")


if __name__ == "__main__":
    print("\n── Centum Intelligence Setup ──\n")
    make_dirs()
    check_env()
    load_excel()
    ingest_pdfs()
    print("\n✓ Setup complete. Next steps:")
    print("  Terminal chat : python cli.py")
    print("  API server    : uvicorn src.ui.app:app --reload --port 8000")
    print("  API docs      : http://localhost:8000/docs\n")

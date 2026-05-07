import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).resolve().parents[2]
DATA_DIR   = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma_db"
DB_PATH    = DATA_DIR / "centum_financials.db"
MEMORY_DB  = DATA_DIR / "agent_memory.db"
DOCS_DIR   = BASE_DIR / "docs"          # drop your PDFs here

# ── API Keys ───────────────────────────────────────────────────────────────
GROQ_API_KEY   = os.getenv("GROQ_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

# ── Model settings ─────────────────────────────────────────────────────────
GROQ_MODEL       = "llama-3.1-8b-instant"  
GROQ_MODEL_FAST  = "llama-3.1-8b-instant"      # fallback if rate-limited
EMBED_MODEL      = "sentence-transformers/all-MiniLM-L6-v2"  # free, local
TEMPERATURE      = 0.0
MAX_TOKENS       = 2048

# ── RAG settings ───────────────────────────────────────────────────────────
CHUNK_SIZE    = 1000
CHUNK_OVERLAP = 150
TOP_K_DOCS    = 5

# ── CORS (allow the React/HTML frontend) ───────────────────────────────────
ALLOWED_ORIGINS = ["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:8000"]

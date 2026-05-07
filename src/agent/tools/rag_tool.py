"""
RAG Tool — PDF ingestion + semantic retrieval
Uses HuggingFace embeddings (free, local) + ChromaDB (persistent)
"""
from __future__ import annotations
import logging
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.tools import Tool

from src.config.settings import (
    CHROMA_DIR, DOCS_DIR, EMBED_MODEL,
    CHUNK_SIZE, CHUNK_OVERLAP, TOP_K_DOCS
)

logger = logging.getLogger(__name__)


# ── Embeddings (loaded once, reused) ──────────────────────────────────────
def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=EMBED_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


# ── Ingest: run once (or when you add new PDFs) ───────────────────────────
def ingest_documents(docs_dir: Path = DOCS_DIR) -> int:
    """Load all PDFs from docs_dir, chunk, embed, and persist to ChromaDB."""
    pdf_files = list(docs_dir.glob("*.pdf"))
    if not pdf_files:
        logger.warning(f"No PDFs found in {docs_dir}")
        return 0

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " "],
    )

    all_chunks = []
    for pdf in pdf_files:
        logger.info(f"Loading: {pdf.name}")
        try:
            loader = PyPDFLoader(str(pdf))
            pages  = loader.load()
            chunks = splitter.split_documents(pages)
            # Tag each chunk with source filename
            for chunk in chunks:
                chunk.metadata["source_file"] = pdf.name
            all_chunks.extend(chunks)
        except Exception as e:
            logger.error(f"Failed to load {pdf.name}: {e}")

    if not all_chunks:
        return 0

    embeddings = get_embeddings()
    vectorstore = Chroma(
        collection_name="centum_docs",
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    vectorstore.add_documents(all_chunks)
    logger.info(f"Indexed {len(all_chunks)} chunks from {len(pdf_files)} PDFs")
    return len(all_chunks)


# ── Retriever ─────────────────────────────────────────────────────────────
def get_vectorstore() -> Chroma:
    return Chroma(
        collection_name="centum_docs",
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR),
    )


def rag_search(query: str) -> str:
    """Semantic search over Centum annual reports and AGM documents."""
    try:
        vs   = get_vectorstore()
        docs = vs.similarity_search(query, k=TOP_K_DOCS)
        if not docs:
            return "No relevant documents found for this query."

        results = []
        for i, doc in enumerate(docs, 1):
            src = doc.metadata.get("source_file", "unknown")
            pg  = doc.metadata.get("page", "?")
            results.append(f"[{i}] Source: {src} (page {pg})\n{doc.page_content.strip()}")

        return "\n\n---\n\n".join(results)
    except Exception as e:
        logger.error(f"RAG search error: {e}")
        return f"RAG retrieval failed: {e}"


# ── LangChain Tool wrapper ─────────────────────────────────────────────────
rag_tool = Tool(
    name="rag_tool",
    func=rag_search,
    description=(
        "Search Centum Investment Company's annual reports, AGM minutes, and "
        "strategic documents. Use for qualitative questions about strategy, "
        "subsidiaries, Centum 5.0 goals, ESG, portfolio descriptions, and "
        "management commentary. Input: a natural language query string."
    ),
)

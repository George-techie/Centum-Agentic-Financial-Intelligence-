# 🧠 Centum Intelligence Research Agent

> AI-powered research agent for Centum Investments PLC with persistent memory — uses RAG, hybrid retrieval, and LLM reasoning to answer financial and strategic questions across sessions.

---

## 📌 Overview

**Centum Intelligence** is an agentic AI research assistant designed specifically for **Centum Investments PLC**, one of East Africa's leading investment companies listed on the Nairobi Securities Exchange.

The agent ingests Centum's annual reports, financial statements, and structured Excel data, then uses a multi-agent architecture powered by GPT-4 to answer complex questions about strategy, financials, subsidiaries, and market performance — all with **persistent memory across sessions**.

Whether you are an investor, analyst, or researcher, Centum Intelligence lets you ask natural language questions like:

- *"Has Centum increased or reduced its debt levels from 2022 to 2025?"*
- *"What are the latest progress updates for the Vipingo Special Economic Zone?"*
- *"Is Centum's debt reduction strategy aligned with its Centum 5.0 goals?"*
- *"Should Centum expand into the Kigali real estate market?"*

---

## 🏗️ Architecture

```
User Query
    │
    ▼
┌─────────────────┐
│  Planner Agent  │  ← Selects the right tool for the query
│   (GPT-4)       │
└────────┬────────┘
         │
    ┌────┴──────────────┐
    │         │         │
    ▼         ▼         ▼
┌────────┐ ┌────────┐ ┌─────────────┐
│RAG Tool│ │SQL Tool│ │Tavily Web   │
│ChromaDB│ │SQLite  │ │Search Tool  │
└────────┘ └────────┘ └─────────────┘
         │
         ▼
┌──────────────────┐
│  Manager Agent   │  ← Synthesizes final answer
│    (GPT-4)       │
└──────────────────┘
         │
         ▼
┌──────────────────┐
│ Persistent Memory│  ← SQLite — remembers across sessions
│   (SQLite DB)    │
└──────────────────┘
         │
         ▼
┌──────────────────┐
│  Gradio Chat UI  │  ← Interactive interface with trace logs
└──────────────────┘
```

---

## ✨ Key Features

- **🔍 Hybrid Retrieval** — Combines semantic search (OpenAI embeddings + ChromaDB) with keyword search for accurate document retrieval
- **🧠 Persistent Memory** — SQLite-backed memory store remembers user context, preferences, and prior queries across sessions
- **💰 Financial SQL Queries** — Structured financial data from Excel loaded into SQLite for precise numerical queries
- **🌐 Live Web Search** — Tavily integration for real-time news and external market data
- **🤖 Multi-Agent Architecture** — Planner Agent routes queries; Manager Agent synthesizes the final answer
- **💬 Gradio Chat UI** — Clean interactive chat interface with agent trace logging
- **📊 Automated Evaluation** — Built-in test suite covering memory, retrieval, financial queries, and reasoning

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| LLM | OpenAI GPT-4 |
| Embeddings | OpenAI Embeddings + HuggingFace |
| Vector Database | ChromaDB (persistent) |
| Memory Store | SQLite |
| Financial Data | SQLite (loaded from Excel) |
| Web Search | Tavily |
| Agent Framework | LangChain |
| UI | Gradio |
| Language | Python 3.10+ |

---

## 📁 Project Structure

```
Centum-Intelligence/
├── Company_Research_Agent_Centum_Investments_PLC.ipynb  ← Main notebook
├── Centum.xlsx                                           ← Financial data
├── content/
│   ├── chroma_openai/                                   ← ChromaDB vector store
│   └── centum_financials.db                             ← SQLite financial DB
├── agent_memory_openai.db                               ← Persistent memory DB
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- OpenAI API key
- Tavily API key

### Installation

```bash
git clone https://github.com/George-techie/Centum-Intelligence.git
cd Centum-Intelligence
pip install -r requirements.txt
```

### Set API Keys

```python
import os
os.environ["OPENAI_API_KEY"] = "your_openai_api_key"
os.environ["TAVILY_API_KEY"] = "your_tavily_api_key"
```

### Run the Notebook

Open and run `Company_Research_Agent_Centum_Investments_PLC.ipynb` in Jupyter or Google Colab.

### Launch the Gradio UI

The last cell of the notebook launches the chat interface:

```python
demo.launch(share=True, show_error=True)
```

This gives you a public shareable link to the chat UI.

---

## 🧪 Example Queries

| Category | Example Query |
|---|---|
| **Memory** | *"I am an investor focused on the Vipingo Special Economic Zone. Remember this."* |
| **Memory Recall** | *"What are the latest progress updates for my primary area of interest?"* |
| **Financial** | *"Has Centum increased or reduced its debt levels from 2022 to 2025?"* |
| **Strategy** | *"Is Centum's debt strategy aligned with its Centum 5.0 goals?"* |
| **Market Expansion** | *"Should Centum expand to the Kigali real estate market?"* |
| **Web Search** | *"What is the latest news about Centum Investments?"* |

---

## 🧩 Agent Components

### Planner Agent
Receives the user query and selects the appropriate tool:
- `rag_tool` → qualitative questions (strategy, mission, subsidiaries, team)
- `sql_tool` → numerical/financial questions (revenue, debt, profit, ratios)
- `web_search_tool` → real-time external information and news

### Manager Agent
Synthesizes outputs from all tools into a coherent, well-reasoned final answer using GPT-4.

### Memory Store
SQLite database with three tables:
- `users` — stores user profiles and preferences
- `sessions` — tracks conversation sessions
- `messages` — stores full message history per user

This enables the agent to **remember who you are** and **build on prior research** across multiple sessions.

---

## 📊 Evaluation

The notebook includes an automated test suite covering:

| Category | Description |
|---|---|
| Memory (Set Context) | Agent correctly stores user preferences |
| Memory (Recall) | Agent retrieves context from previous sessions |
| Financial Queries | Accurate numerical answers from structured data |
| RAG Retrieval | Qualitative answers from annual reports |
| Web Search | Real-time external data retrieval |
| Reasoning | Multi-hop strategic analysis |

---

## 🌍 About Centum Investments PLC

Centum Investments is East Africa's leading investment company listed on the Nairobi Securities Exchange. Its portfolio spans real estate (Two Rivers Mall, Vipingo Special Economic Zone), private equity, and financial services across Kenya, Uganda, and Rwanda. The **Centum 5.0** strategy focuses on portfolio optimization and debt reduction through 2025.

---

## 👥 Contributors

- **George-techie**
- **rh0se**
- **bixzare**
- **WanjaWhoopie**

---

## 📄 License

MIT License — free to use for research and educational purposes.

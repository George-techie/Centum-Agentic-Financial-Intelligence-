"""
Planner Agent — decides which tool(s) to call for a given query.
Uses Groq llama-3.3-70b-versatile via LangChain ReAct agent.
"""
from __future__ import annotations
import logging

from langchain_groq import ChatGroq
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import HumanMessage, AIMessage

from src.config.settings import GROQ_API_KEY, GROQ_MODEL, TEMPERATURE, MAX_TOKENS
from src.agent.tools.rag_tool import rag_tool
from src.agent.tools.sql_tool import sql_tool
from src.agent.tools.web_tool import web_tool

logger = logging.getLogger(__name__)

TOOLS = [rag_tool, sql_tool, web_tool]

PLANNER_PROMPT = PromptTemplate.from_template("""
You are the Centum Intelligence Planner Agent — a specialised AI for Centum
Investment Company PLC, East Africa's largest quoted investment company (NSE: CTUM).

You have access to three tools:
{tools}

Tool selection guide:
- rag_tool      → qualitative questions: strategy, subsidiaries, Centum 5.0,
                   ESG, Vipingo, Two Rivers TRIFIC, management commentary
- sql_tool      → numerical/financial: revenue, debt, NAV, profit, ratios,
                   dividends, unit sales, year-on-year comparisons
- web_search_tool → real-time: latest news, current CTUM share price,
                   analyst reports, recent market events

User context from memory: {user_context}
Conversation history:
{chat_history}

Use this format:
Question: the input question you must answer
Thought: which tool is best and why
Action: the action to take — must be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (repeat Thought/Action/Observation if needed)
Thought: I now have enough to answer
Final Answer: a clear, well-structured answer citing sources

Question: {input}
{agent_scratchpad}
""")


def get_planner(user_context: str = "", chat_history: str = "") -> AgentExecutor:
    llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    agent = create_react_agent(llm=llm, tools=TOOLS, prompt=PLANNER_PROMPT)
    return AgentExecutor(
        agent=agent,
        tools=TOOLS,
        verbose=True,
        max_iterations=6,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )


def run_planner(
    query: str,
    user_context: str = "",
    chat_history: list[dict] | None = None,
) -> dict:
    """
    Run the planner agent on a query.
    Returns: {answer, tool_used, sources}
    """
    history_str = ""
    if chat_history:
        for msg in chat_history[-6:]:   # last 3 turns
            role = "User" if msg["role"] == "user" else "Assistant"
            history_str += f"{role}: {msg['content']}\n"

    executor = get_planner(user_context=user_context, chat_history=history_str)

    try:
        result = executor.invoke({
            "input": query,
            "user_context": user_context or "No prior context.",
            "chat_history": history_str or "No prior conversation.",
        })

        answer    = result.get("output", "No answer generated.")
        steps     = result.get("intermediate_steps", [])
        tool_used = steps[-1][0].tool if steps else "none"
        sources   = _extract_sources(steps)

        return {"answer": answer, "tool_used": tool_used, "sources": sources}

    except Exception as e:
        logger.error(f"Planner error: {e}")
        return {
            "answer": f"Agent encountered an error: {e}",
            "tool_used": "none",
            "sources": [],
        }


def _extract_sources(steps: list) -> list[str]:
    sources = []
    for action, observation in steps:
        tool = action.tool
        if tool == "rag_tool":
            # Parse source filenames from observation
            for line in str(observation).split("\n"):
                if "Source:" in line:
                    sources.append(line.strip())
        elif tool == "sql_tool":
            sources.append("centum_financials.db (SQLite)")
        elif tool == "web_search_tool":
            for line in str(observation).split("\n"):
                if line.startswith("Source:"):
                    sources.append(line.replace("Source:", "").strip())
    return list(dict.fromkeys(sources))[:4]   # dedupe, cap at 4

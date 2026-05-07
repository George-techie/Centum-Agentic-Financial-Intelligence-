"""
Manager Agent — synthesises planner tool outputs into a final, polished answer.
Second Groq call: takes raw retrieval + SQL results and writes the response.
"""
from __future__ import annotations
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from src.config.settings import GROQ_API_KEY, GROQ_MODEL, TEMPERATURE, MAX_TOKENS

SYSTEM_PROMPT = """You are the Centum Intelligence Manager Agent — a senior
financial analyst specialising in Centum Investment Company PLC and the East
African investment landscape.

Your role: take raw tool outputs from the Planner and synthesise them into a
clear, professional, well-structured response.

Guidelines:
- Be precise about numbers — always cite the fiscal year (FY2022, FY2024 etc.)
- Reference source documents where relevant (annual report, AGM minutes, etc.)
- Structure longer answers with brief headers or bullet points
- Acknowledge uncertainty when data is incomplete or estimated
- Keep responses focused — no padding or filler
- Never fabricate financial figures
"""


def run_manager(
    original_query: str,
    planner_output: dict,
    user_context: str = "",
) -> str:
    """
    Takes planner result dict {answer, tool_used, sources} and returns
    a polished final answer string.
    """
    llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )

    tool_used = planner_output.get("tool_used", "none")
    raw       = planner_output.get("answer", "")
    sources   = planner_output.get("sources", [])
    src_str   = "\n".join(f"- {s}" for s in sources) if sources else "- Internal knowledge"

    user_msg = f"""Original question: {original_query}

User context: {user_context or 'General analyst'}

Tool used: {tool_used}
Sources consulted:
{src_str}

Raw planner output:
{raw}

Please synthesise the above into a clear, professional final answer.
If the raw output already contains a good answer, refine and format it.
If it's insufficient, note what additional information would be needed.
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_msg),
    ]

    response = llm.invoke(messages)
    return response.content

"""Category 2 - Arithmetic Agent (ReAct tool-calling loop).

The agent uses MCP tools supplied by the in-process FastMCP server
(`mcp_server/category2_mcp_server.py`) for arithmetic, and a
human-in-the-loop `send_email` tool. The frontend talks only to the FastAPI
backend; MCP is an internal tool provider.
"""
from __future__ import annotations

"""
@tool -> Create a Tool
LLM -> Decides Which Tool To Call
ToolNode -> Executes The Requested Tool
Tool Result -> Retured Output to The Agent

Tools Example:-
from langchain_core.tools import tool

@tool
def muliply(a:int, b:int) -> int:
    "Mutiply Two Number"
    return a * b

{
    "name":"muliply",
    "description":"Mutiply Two Number",
    "args_schema":{
        "a":"integer"
        "b":"integer"
    }
}

tools = ["muliply", "add", "web_search"]
tool_nodes = ToolNode(tools)
"""

import os
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.types import Command, interrupt

load_dotenv(__import__("pathlib").Path(__file__).resolve().parents[2] / ".env")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
llm = ChatGoogleGenerativeAI(model=GEMINI_MODEL, temperature=0)

# In-process FastMCP server (tool provider).
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.category2_tools import mcp as _mcp_server
from fastmcp import Client as _MCPClient


async def _mcp_call(name: str, args: dict):
    async with _MCPClient(_mcp_server) as c:
        r = await c.call_tool(name, args)
        # FastMCP returns a CallToolResult; extract the payload.
        if getattr(r, "data", None) is not None:
            return r.data
        # Fallback: parse content.
        try:
            import json

            txt = r.content[0].text if getattr(r, "content", None) else None
            return json.loads(txt) if txt else None
        except Exception:
            return str(r)


# ---------------------------------------------------------------------------
# Tools (async, backed by MCP for arithmetic)
# ---------------------------------------------------------------------------
@tool
async def add(a: float, b: float) -> float:
    """Add two numbers."""
    res = await _mcp_call("add", {"a": a, "b": b})
    return res if res is not None else a + b


@tool
async def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    res = await _mcp_call("multiply", {"a": a, "b": b})
    return res if res is not None else a * b


@tool
async def divide(a: float, b: float) -> float:
    """Divide a by b."""
    res = await _mcp_call("divide", {"a": a, "b": b})
    return res if res is not None else (float("inf") if b == 0 else a / b)


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email (approval-gated). Pauses for human approval before sending."""
    decision = interrupt({"to": to, "subject": subject, "body": body, "action": "Approve sending this email?"})
    if decision.get("approved"):
        return f"Email sent to {to}"
    return "Email cancelled by user"


TOOLS = [add, multiply, divide, send_email]
llm_with_tools = llm.bind_tools(TOOLS)
tool_node = ToolNode(TOOLS)


# ---------------------------------------------------------------------------
# State + nodes (async)
# ---------------------------------------------------------------------------
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


async def llm_call(state: AgentState) -> dict:
    msg = await llm_with_tools.ainvoke(state["messages"])
    content = msg.content
    if isinstance(content, list):
        content = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in content)
        msg = msg.model_copy(update={"content": content})
    return {"messages": [msg]}


def should_continue(state: AgentState) -> str:
    last = state["messages"][-1]
    if isinstance(last, AIMessage) and getattr(last, "tool_calls", None):
        return "tools"
    return "end"


def build_agent():
    g = StateGraph(AgentState)
    g.add_node("llm", llm_call)
    g.add_node("tools", tool_node)
    
    g.add_edge(START, "llm")
    g.add_conditional_edges("llm", should_continue, {"tools": "tools", "end": END})
    g.add_edge("tools", "llm")
    return g.compile(checkpointer=InMemorySaver())


agent = build_agent()


if __name__ == "__main__":
    import asyncio
    import uuid

    async def main():
        cfg = {"configurable": {"thread_id": str(uuid.uuid4())}}
        out = await agent.ainvoke({"messages": [("user", "What is (3 + 5) * 2?")]}, config=cfg)
        print("ANSWER:", out["messages"][-1].content)

    asyncio.run(main())

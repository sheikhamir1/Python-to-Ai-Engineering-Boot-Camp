"""
Phase 1 / Step 1.2: State Mutation Rules (Reducers)

Problem from Step 1.1:
  Returning State OVERWRITES every field. Two nodes both appending to `logs`
  means the second return clobbers the first.

LangGraph has TWO official ways to solve this:

  1. Built-in reducers:  operator.add     (simple append for lists)
  2. Prebuilt reducer:   add_messages     (smart append with message IDs)

We will demonstrate BOTH. The custom `merge_lists` function is kept for the
overwrite-vs-append comparison, but in real projects use #1 or #2 instead.

Demonstration:
  A) WITHOUT any reducer        → logs overwritten (node2 clobbers node1)
  B) WITH operator.add          → logs appended (LangGraph built-in)
  C) WITH add_messages          → messages appended + dedup (Phase 3 preview)
  D) WITH MessageState          
"""

from typing import Annotated

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage
from pydantic import BaseModel
import operator


# ============================================================
# A) WITHOUT Reducer — the problem (overwrite)
# ============================================================

class OverwriteState(BaseModel):
    logs: list[str]


def write_log_a(state: OverwriteState) -> OverwriteState:
    """Node 1: writes 'Task A done' to logs."""
    state.logs = ["Task A done"]
    return state


def write_log_b(state: OverwriteState) -> OverwriteState:
    """Node 2: writes 'Task B done' to logs.

    PROBLEM: This REPLACES the entire logs list.
    'Task A done' is silently lost.
    """
    state.logs = ["Task B done"]
    return state


def build_overwrite_graph() -> StateGraph:
    builder = StateGraph(OverwriteState)

    builder.add_node("write_a", write_log_a)
    builder.add_node("write_b", write_log_b)

    builder.add_edge(START, "write_a")
    builder.add_edge("write_a", "write_b")
    builder.add_edge("write_b", END)
    return builder.compile()


# ============================================================
# B) WITH operator.add — Python built-in reducer
# ============================================================

class AddState(BaseModel):

    logs: Annotated[list[str], operator.add]
    # logs: Annotated[list[str], lambda old, new: (old or []) + new]


def write_log_c(state: AddState) -> AddState:
    """Node 1: returns ['Task C done'].

    With the reducer, this MERGES with existing logs
    instead of overwriting them.
    """
    state.logs = ["Task C done"]
    return state


def write_log_d(state: AddState) -> AddState:
    """Node 2: returns ['Task D done'].

    With the reducer, this APPENDS to logs.
    Final result: ['Task C done', 'Task D done']
    """
    state.logs = ["Task D done"]
    return state


def build_add_graph() -> StateGraph:
    builder = StateGraph(AddState)
    builder.add_node("write_c", write_log_c)
    builder.add_node("write_d", write_log_d)

    builder.add_edge(START, "write_c")
    builder.add_edge("write_c", "write_d")
    builder.add_edge("write_d", END)
    return builder.compile()


# ============================================================
# C) WITH add_messages — LangGraph's prebuilt message reducer
# ============================================================

class MessageState(BaseModel):
    messages: Annotated[list, add_messages]


def send_message(state: MessageState) -> MessageState:
    """First node: injects a HumanMessage into the state."""
    state.messages = [HumanMessage(content="Hello!")]
    return state


def reply_message(state: MessageState) -> MessageState:
    """Second node: injects an AIMessage.

    add_messages handles:
      - Appending new messages
      - Deduplicating by message ID (if updating an existing message)
      - Deserializing dicts into proper Message objects
    """
    state.messages = [AIMessage(content="Hi there! How can I help?")]
    return state


def build_messages_graph() -> StateGraph:
    builder = StateGraph(MessageState)
    
    builder.add_node("send", send_message)
    builder.add_node("reply", reply_message)
    
    builder.add_edge(START, "send")
    builder.add_edge("send", "reply")
    builder.add_edge("reply", END)
    return builder.compile()


if __name__ == "__main__":
    print("=== A) WITHOUT Reducer (overwrite) ===")
    app_a = build_overwrite_graph()
    result_a = app_a.invoke({"logs": []})
    logs_a = result_a["logs"] if isinstance(result_a, dict) else result_a.logs
    print(f"logs: {logs_a}")
    print(f"=> {len(logs_a)} item(s) -- 'Task A done' was overwritten")

    print("\n=== B) WITH operator.add (built-in reducer) ===")
    app_b = build_add_graph()
    result_b = app_b.invoke({"logs": []})
    logs_b = result_b["logs"] if isinstance(result_b, dict) else result_b.logs
    print(f"logs: {logs_b}")
    print(f"=> {len(logs_b)} items -- both 'Task C done' and 'Task D done' survived")

    print("\n=== C) WITH add_messages (prebuilt reducer) ===")
    app_c = build_messages_graph()
    result_c = app_c.invoke({"messages": []})
    msgs_c = result_c["messages"] if isinstance(result_c, dict) else result_c.messages
    print(f"messages: {[m.content for m in msgs_c]}")
    print(f"=> {len(msgs_c)} messages -- HumanMessage + AIMessage both preserved")

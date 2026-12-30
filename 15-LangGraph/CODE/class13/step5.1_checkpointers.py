"""
Phase 5 / Step 5.1: Database Memory (Checkpointers & Thread IDs)

Problem from Phases 1-4:
  All previous graphs used NO checkpointer. The State lived only in
  memory during a single app.invoke() call. If the script ended or
  the process restarted, all conversation history was lost.

Solution:
  Attach a checkpointer to the graph at compile time. The checkpointer
  saves a snapshot of the State to persistent storage after EVERY
  node runs. Use a "thread_id" in the config to scope each conversation.
  When you re-invoke with the same thread_id, the graph resumes from
  the last checkpoint -- the state is restored.

What problem it solves:
  Production durability. If your server restarts, the conversation
  continues where it left off because the state was saved to SQLite.
  This demo uses SqliteSaver (file-based, no external dependencies)
  instead of PostgresSaver to run without a database server.

Key imports:
  - from langgraph.checkpoint.sqlite import SqliteSaver
      A file-based checkpointer. State is saved to a local SQLite
      database file (e.g., ./checkpoints.db). No server needed.
      In production, replace with PostgresSaver for multi-worker
      deployments.

  - PostgresSaver.from_conn_string / SqliteSaver.from_conn_string
      A context manager that creates the saver and initializes tables.
      For SqliteSaver, pass the file path directly (e.g., "checkpoints.db").
      For PostgresSaver, pass the connection URL.

  - config={"configurable": {"thread_id": "user_123"}}
      The thread_id scopes each conversation. Same thread_id = same
      session history. Different thread_id = fresh session.
"""

import os
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "checkpoints.db")


# ============================================================
# STEP 1: Define State Schema
# ============================================================
class State(BaseModel):
    messages: Annotated[list, add_messages]
    counter: int = 0


# ============================================================
# STEP 2: Define Nodes
# ============================================================
def create_llm():
    """Create and return the LLM instance."""
    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )


def chatbot_node(state: State) -> State:
    """Node: calls the LLM and increments the conversation counter."""
    llm = create_llm()
    response = llm.invoke(state.messages)
    state.messages = [response]
    state.counter += 1
    return state


# ============================================================
# STEP 3: Build the Graph
# ============================================================
def build_graph(checkpointer) -> StateGraph:
    """Compile the graph with a checkpointer.

    The checkpointer is passed at compile time, not invoke time.
    Once compiled, every node execution is checkpointed automatically.
    """
    builder = StateGraph(State)
    builder.add_node("chatbot", chatbot_node)

    builder.add_edge(START, "chatbot")
    builder.add_edge("chatbot", END)
    return builder.compile(checkpointer=checkpointer)


# ============================================================
# STEP 4: Run with Checkpointing (Main Demo)
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("DEMONSTRATION: SqliteSaver + Thread IDs + LLM")
    print("=" * 60)
    print()
    print(f"Database: {DB_PATH}")
    print()

    # --- Create the checkpointer and compile the app ---
    # SqliteSaver persists state to a local SQLite database file
    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        app = build_graph(checkpointer)

        # --- Thread ID: scopes each conversation ---
        # Same thread_id resumes from last checkpoint
        # Different thread_id starts a fresh session
        thread_id = "user_123"
        config = {"configurable": {"thread_id": thread_id}}

        # --- Run 1: First message ---
        print(">>> Run 1: First message to thread 'user_123'")
        result1 = app.invoke(
            {"messages": [HumanMessage(content="What is the capital of France?")], "counter": 0},
            config=config,
        )
        text1 = result1["messages"][-1].content
        print(f"  Counter: {result1['counter']}")
        print(f"  LLM: {text1[:100]}...")
        print()

        # --- Run 2: Second message (SAME thread) ---
        print(">>> Run 2: Second message to SAME thread 'user_123'")
        print("  (Graph resumes from checkpoint -- LLM sees history)")
        result2 = app.invoke(
            {"messages": [HumanMessage(content="What about the capital of Japan?")]},
            config=config,
        )
        text2 = result2["messages"][-1].content
        print(f"  Counter: {result2['counter']}")
        print(f"  LLM: {text2[:100]}...")
        print()

        # --- Run 3: New thread (fresh start) ---
        print(">>> Run 3: New thread 'user_456' (fresh start)")
        config2 = {"configurable": {"thread_id": "user_456"}}
        result3 = app.invoke(
            {"messages": [HumanMessage(content="Tell me a joke.")]},
            config=config2,
        )
        text3 = result3["messages"][-1].content
        print(f"  Counter: {result3['counter']}")
        print(f"  LLM: {text3[:100]}...")
        print()

        # --- Show checkpoint counts ---
        ckpts_123 = list(checkpointer.list(config))
        ckpts_456 = list(checkpointer.list(config2))
        print(f"Checkpoints: 'user_123' has {len(ckpts_123)}, 'user_456' has {len(ckpts_456)}")
        print()
        print("Notice: The LLM in 'user_123' saw BOTH the France and Japan")
        print("questions across two separate invoke() calls -- the state")
        print("persisted in SQLite. 'user_456' started completely fresh.")
        print("The database file at", DB_PATH, "survives script restarts.")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

WHAT IS A CHECKPOINTER?
=======================

  A checkpointer is a persistence layer for LangGraph. After EVERY
  node runs, the checkpointer saves a snapshot of the entire State
  to its backing store (SQLite, PostgreSQL, Redis, etc.).

  Each snapshot is called a "checkpoint". Checkpoints are chained:
  checkpoint_n -> checkpoint_n-1 -> ... -> checkpoint_1 -> input

  This chaining enables:
    - Resume after restart (Step 5.1)
    - Time travel / replay / fork (Step 5.5)
    - Human-in-the-loop interrupts (Step 5.2)

WHY PASS THE CHECKPOINTER AT COMPILE TIME?
==========================================

    app = builder.compile(checkpointer=checkpointer)

  The checkpointer is part of the graph's RUNTIME, not its structure.
  You define the graph structure (nodes, edges) independently of
  where state is stored. Then at compile time you attach the
  persistence layer.

  This means you can:
    - Develop locally with SqliteSaver
    - Deploy to production with PostgresSaver
    - Switch without changing any node logic

THE THREAD_ID -- scoping conversations
======================================

  config = {"configurable": {"thread_id": "user_123"}}

  The thread_id is a string you choose. It identifies a single
  conversation thread. All checkpoints with the same thread_id
  form a chain.

  Key behaviors:
    - Same thread_id + new invoke() -> resumes from last checkpoint
    - Different thread_id -> starts a new state history
    - No thread_id -> LangGraph generates a random one

  This is how you run thousands of independent conversations against
  the same graph without them interfering.

HOW THE RESUME WORKS IN THIS DEMO
=================================

  Run 1 (thread 'user_123'):
    - Graph starts fresh, counter=0
    - invoke() passes {"counter": 0, "messages": [HumanMessage]}
    - chatbot_node runs: LLM responds, counter becomes 1
    - Checkpoint 1 saved to SQLite: {counter: 1, messages: [...]}

  Run 2 (same thread_id, input omits counter):
    - Graph loads Checkpoint 1: counter=1, messages=[history...]
    - invoke() passes {"messages": [HumanMessage("Japan?")]}
      -> "counter" is NOT in the input, so the checkpoint value (1)
         is preserved
    - chatbot_node runs: LLM sees ALL messages (France + Japan),
      responds, counter becomes 2
    - Checkpoint 2 saved: {counter: 2, messages: [history...]}

  IMPORTANT: invoke() MERGES the input with the checkpoint state.
  Fields absent from the input are PRESERVED from the checkpoint.
  This is how conversation history accumulates across calls.

SQLITE vs POSTGRES
==================

  SqliteSaver:
    - State lives in a local SQLite file (e.g., ./checkpoints.db)
    - Persists across process restarts on the same machine
    - Single-writer only (good for single-process apps)
    - No external dependencies (no Docker, no server)
    - Good for: local apps, development, single-worker deployments

  PostgresSaver:
    - State lives in PostgreSQL database tables
    - Persists across process restarts
    - Supports concurrent access (multiple workers/processes)
    - Requires a PostgreSQL server (Docker or managed)
    - Good for: production, multi-worker deployments

  The checkpoint API (compile, invoke, list, get) is identical
  between SqliteSaver and PostgresSaver. Only the backing store differs.

CHECKPOINTER SETUP
==================

  SqliteSaver.from_conn_string("checkpoints.db")
    is a context manager. Pass the file path directly (not a URL).
    Tables are created automatically on first use -- no explicit
    setup() call needed.

  PostgresSaver.from_conn_string("postgresql://...")
    is a context manager. You MUST call .setup() to create
    tables on first run:
      with PostgresSaver.from_conn_string(conn_str) as checkpointer:
          checkpointer.setup()
          app = builder.compile(checkpointer=checkpointer)

  Both create the same tables (checkpoints, checkpoint_blobs,
  checkpoint_writes, checkpoint_runs).

WHEN TO USE THIS PATTERN
========================

  Use when:
    - You need conversation history to persist across restarts
    - You want to support human-in-the-loop (Step 5.2)
    - You plan to implement time-travel debugging (Step 5.5)
    - Multiple workers need to share conversation state (Postgres)

  For local development, SqliteSaver is sufficient. For production
  with multiple workers, use PostgresSaver.
"""
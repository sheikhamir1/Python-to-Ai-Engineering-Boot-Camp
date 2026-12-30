"""
Phase 6 / Step 6.2: Execution Introspection (runtime + LLM)

Problem from Step 6.1:
  Retry policies and error handlers make nodes resilient, but
  nodes still operate in a black box. You cannot see runtime
  metadata like thread_id, run_id, or retry attempts from inside
  a node. You cannot inspect execution context for logging,
  tracing, or conditional behavior.

  Additionally, runtime metadata alone is not actionable — it
  needs human-readable interpretation. An LLM can transform raw
  execution info into actionable insights and natural-language
  trace logs.

Solution:
  Nodes can accept a second `config` parameter. The config contains
  `configurable.__pregel_runtime`, which has an `execution_info`
  object with thread_id, run_id, node_attempt, checkpoint_id, etc.

  We integrate an LLM to:
  - Interpret runtime metadata and generate insights
  - Format trace log entries in natural language
  - Analyze whether a retry is safe based on execution context

What problem it solves:
  Logging: Tag log entries with thread_id and node_attempt.
  Tracing: Track a request across the entire graph execution.
  Conditional behavior: Skip external calls on retries, route
  differently based on execution context.
  Human-readable insights: LLM transforms raw metadata into
  actionable, natural-language observations.

Key imports:
  - config parameter in node function:
      def my_node(state, config) -> State:
          runtime = config["configurable"]["__pregel_runtime"]
          thread_id = runtime.execution_info.thread_id
          ...

  - from langchain_google_genai import ChatGoogleGenerativeAI
      LLM for interpreting runtime metadata and generating
      natural-language trace entries.

  - Runtime metadata fields:
      - thread_id: the conversation/thread this node runs in
      - run_id: the unique identifier for this graph run
      - node_attempt: how many times this node has been attempted (1, 2, 3...)
      - checkpoint_id: the current checkpoint being restored from
      - task_id: unique ID for this specific task invocation
      - node_first_attempt_time: when the first attempt started
"""

import os
import time

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel
from typing import Annotated

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "checkpoints6_2.db")


# ============================================================
# STEP 1: Define State Schema
# ============================================================
class State(BaseModel):
    """State for an introspection demo with LLM-powered analysis.

    Fields:
      - counter: a simple counter
      - last_runtime_info: stores the last extracted runtime info
      - trace_log: a list of log entries with timestamps and metadata
      - messages: conversation history for LLM interaction
      - analysis: LLM-generated insight about the current execution
    """
    counter: int = 0
    last_runtime_info: dict = {}
    trace_log: list = []
    messages: Annotated[list, add_messages] = []
    analysis: str = ""


# ============================================================
# STEP 2: Define Nodes with Runtime Introspection + LLM
# ============================================================
def introspect_node(state: State, config) -> State:
    """Node: demonstrates runtime introspection + LLM analysis.

    Extracts execution metadata from the config parameter,
    uses it for logging and tracing, and calls an LLM to
    generate a natural-language interpretation of the runtime context.
    """
    # Extract runtime info from the config
    runtime = config.get("configurable", {}).get("__pregel_runtime")
    execution_info = runtime.execution_info if runtime else None

    if execution_info:
        thread_id = execution_info.thread_id
        run_id = execution_info.run_id
        node_attempt = execution_info.node_attempt
        checkpoint_id = execution_info.checkpoint_id
        task_id = execution_info.task_id
        first_attempt_time = execution_info.node_first_attempt_time
    else:
        thread_id = "unknown"
        run_id = "unknown"
        node_attempt = 1
        checkpoint_id = "unknown"
        task_id = "unknown"
        first_attempt_time = None

    # Increment counter (not idempotent on retry!)
    state.counter += 1

    # Log the runtime info
    log_entry = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "thread_id": thread_id,
        "run_id": run_id,
        "node_attempt": node_attempt,
        "checkpoint_id": checkpoint_id[:12] if checkpoint_id else "unknown",
        "task_id": task_id[:12] if task_id else "unknown",
        "counter": state.counter,
    }
    state.trace_log.append(log_entry)

    # Store the last runtime info in state
    state.last_runtime_info = {
        "thread_id": thread_id,
        "run_id": run_id,
        "node_attempt": node_attempt,
        "counter": state.counter,
    }

    # Use LLM to generate insight about the runtime context
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    insight_prompt = HumanMessage(content=f"Given this execution context: thread_id={thread_id}, run_id={run_id}, node_attempt={node_attempt}, current counter={state.counter}. Generate a one-sentence insight about what this means for the execution flow.")
    response = llm.invoke([insight_prompt])
    llm_insight = response.content
    if isinstance(llm_insight, list):
        llm_insight = " ".join(
            t.get("text", "") for t in llm_insight if isinstance(t, dict)
        )
    state.analysis = llm_insight
    state.messages.append(AIMessage(content=llm_insight))

    print(f"  [introspect_node] Attempt #{node_attempt}")
    print(f"    thread_id: {thread_id}")
    print(f"    run_id: {run_id}")
    print(f"    checkpoint_id: {checkpoint_id[:12] if checkpoint_id else 'N/A'}")
    print(f"    task_id: {task_id[:12] if task_id else 'N/A'}")
    print(f"    counter: {state.counter}")
    print(f"    LLM insight: {llm_insight}")
    return state


def log_context_node(state: State, config) -> State:
    """Node: logs context using runtime info + LLM for trace formatting.

    Uses runtime metadata to create traces that follow a request
    across the graph, and the LLM to format human-readable trace entries.
    """
    runtime = config.get("configurable", {}).get("__pregel_runtime")

    if runtime:
        exec_info = runtime.execution_info
        thread_id = exec_info.thread_id
        run_id = exec_info.run_id or "none"
        node_attempt = exec_info.node_attempt

        # Use LLM to format a human-readable trace message
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=os.environ["GOOGLE_API_KEY"],
        )
        trace_prompt = HumanMessage(content=f"Format this execution trace as a single concise line: thread={thread_id[:8]}, run={run_id[:8]}, attempt={node_attempt}, counter={state.counter}, analysis={state.analysis}.")
        response = llm.invoke([trace_prompt])
        llm_trace = response.content
        if isinstance(llm_trace, list):
            llm_trace = " ".join(
                t.get("text", "") for t in llm_trace if isinstance(t, dict)
            )

        trace_msg = llm_trace
        state.trace_log.append(trace_msg)
        state.messages.append(AIMessage(content=trace_msg))
        print(f"  [log_context] {trace_msg}")
    return state


# ============================================================
# STEP 3: Build the Graph
# ============================================================
def build_graph(checkpointer=None) -> StateGraph:
    """Compile the graph with optional checkpointer.

    No special configuration needed to access runtime info.
    Simply accept the `config` parameter in each node.
    """
    builder = StateGraph(State)
    builder.add_node("introspect", introspect_node)
    builder.add_node("log_context", log_context_node)

    builder.add_edge(START, "introspect")
    builder.add_edge("introspect", "log_context")
    builder.add_edge("log_context", END)
    return builder.compile(checkpointer=checkpointer)


# ============================================================
# STEP 4: Run the Demo
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("DEMONSTRATION: Execution Introspection (runtime + LLM)")
    print("=" * 60)
    print()

    # Test 1: Without checkpointer (stateless run)
    print(">>> Test 1: Single run without checkpointer (LLM insight)")
    print()
    app1 = build_graph()

    result1 = app1.invoke(
        {"counter": 0, "last_runtime_info": {}, "trace_log": [],
         "messages": [], "analysis": ""},
        config={"configurable": {"thread_id": "introspect_thread_1"}},
    )

    print()
    print(f"  Counter: {result1['counter']}")
    print(f"  Runtime info: {result1['last_runtime_info']}")
    print(f"  LLM insight: {result1['analysis']}")
    print(f"  Trace log entries: {len(result1['trace_log'])}")
    print()

    # Test 2: With checkpointer (demonstrate thread_id persistence + resume)
    print(">>> Test 2: Run with checkpointer (thread_id tracking + LLM)")
    print()

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        checkpointer.setup()
        app2 = build_graph(checkpointer)

        thread_id = "introspect_thread_2"

        # First run
        print(">>> First invoke:")
        result2a = app2.invoke(
            {"counter": 0, "last_runtime_info": {}, "trace_log": [],
             "messages": [], "analysis": ""},
            config={"configurable": {"thread_id": thread_id}},
        )

        # Second run (same thread_id - resumes from checkpoint)
        print()
        print(">>> Second invoke (same thread_id - state persists):")
        result2b = app2.invoke(
            {"last_runtime_info": {}, "trace_log": [], "messages": [], "analysis": ""},
            config={"configurable": {"thread_id": thread_id}},
        )

        print()
        print(f"  After first invoke: counter={result2a['counter']}, LLM insight: {result2a['analysis']}")
        print(f"  After second invoke: counter={result2b['counter']}, LLM insight: {result2b['analysis']}")
        print(f"  (Counter incremented because state persists on the checkpointer)")
        print()

    # Test 3: Demonstrate runtime info fields + LLM trace
    print(">>> Test 3: Full runtime info breakdown (with LLM trace)")
    print()
    app3 = build_graph()
    result3 = app3.invoke(
        {"counter": 0, "last_runtime_info": {}, "trace_log": [],
         "messages": [], "analysis": ""},
        config={"configurable": {"thread_id": "full_info_thread"}},
    )

    runtime_info = result3["last_runtime_info"]
    print(f"  Available runtime fields:")
    print(f"    thread_id: {runtime_info.get('thread_id')}")
    print(f"    run_id: {runtime_info.get('run_id')}")
    print(f"    node_attempt: {runtime_info.get('node_attempt')}")
    print(f"    counter: {runtime_info.get('counter')}")
    print(f"  LLM insight: {result3['analysis']}")
    print()
    print(f"  LLM trace log entries:")
    for entry in result3.get("trace_log", []):
        if isinstance(entry, str) and "thread=" in entry:
            print(f"  {entry}")
    print()

    print(">>> Key observations:")
    print("  1. The config parameter gives access to runtime metadata")
    print("  2. thread_id links all nodes in the same conversation")
    print("  3. run_id identifies the specific graph execution")
    print("  4. node_attempt tracks retries (for retry-aware logic)")
    print("  5. Trace logs use LLM to format human-readable entries")
    print("  6. LLM insights interpret what the runtime metadata means")
    print("  7. State persists across invokes with the same thread_id")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

HOW RUNTIME INTROSPECTION WORKS
===============================

  In LangGraph, every node function can accept a second parameter:
  `config`. This config is the RunnableConfig, which contains both
  user-configurable values and internal runtime metadata.

  The runtime metadata is accessible via:
      runtime = config["configurable"]["__pregel_runtime"]
      execution_info = runtime.execution_info

  The config parameter is OPTIONAL. If your node doesn't need it,
  just define `def my_node(state) -> State:` and LangGraph will
  call it with just the state.

WHY RUNTIME INTROSPECTION MATTERS
=================================

  1. Logging & Tracing:
     Tag every log entry with thread_id and run_id so you can
     reconstruct the full execution flow from logs. Use an LLM to
     format trace entries in natural language for readability.

  2. Idempotency / Retry Awareness:
     Check node_attempt to avoid duplicate work on retries:
         if config["configurable"]["__pregel_runtime"].execution_info.node_attempt > 1:
             # Skip external API call, use cached result
             return state

  3. Conditional Behavior:
     Nodes can behave differently based on their execution context:
       - Different logging level for retry attempts
       - Different error handling for first attempt vs retry
       - Route differently based on thread type

  4. LLM-Powered Insights:
     Use the LLM inside nodes to interpret runtime metadata and
     generate actionable insights. For example, the LLM can:
       - Assess whether a retry is safe based on the error context
       - Summarize execution traces for debugging
       - Generate human-readable status updates for the user

EXECUTION_INFO FIELDS
=====================

  The ExecutionInfo dataclass contains:

  - thread_id (str): Unique identifier for the conversation thread.
    All nodes in the same invoke() call share this.

  - run_id (str | None): Unique identifier for this specific graph run.
    None if no checkpointer is used.

  - node_attempt (int): How many times THIS node has been attempted.
    Starts at 1. Increments on each retry.

  - checkpoint_id (str): The ID of the current checkpoint.
    Useful for correlating with the checkpointer's stored data.

  - task_id (str): Unique ID for this specific task execution.

  - node_first_attempt_time (float): Unix timestamp of the first
    attempt for this node. Useful for timing analysis.

  - checkpoint_ns (str): The checkpoint namespace (usually the
    graph name + a UUID).

LLM + RUNTIME INTROSPECTION PATTERN
===================================

  A powerful pattern combining LLM with runtime introspection:

  1. Extract execution_info in each node
  2. Pass the metadata to an LLM with a prompt like:
     "Given thread_id=X, node_attempt=Y, error=Z, what should
     the node do next? Should it retry, skip, or escalate?"
  3. Use the LLM's response to make runtime decisions

  This enables AI-powered observability and adaptive behavior.

WHEN TO USE RUNTIME INTROSPECTION
=================================

  Use when:
    - You need to trace execution across nodes
    - You want retry-aware behavior (skip work on retries)
    - You need thread_id for user-specific logging
    - You want LLM-powered insights from execution metadata

  Do NOT use when:
    - The node is purely computational
    - You don't need execution context
    - You want to keep the node signature simple
    - when you don`t No What do 

  Tip: The config parameter is optional. Only add it when you
  need it. Keep simple nodes as `def node(state) -> State:`.

RUNTIME vs CHECKPOINTER
=======================

  The runtime object (__pregel_runtime) is ephemeral -- it exists
  only during execution and is not persisted. It is the in-memory
  view of the execution context.

  The checkpointer persists the State. If you resume from a
  checkpoint, the runtime object is freshly created for the
  resumed execution.

NEXT STEPS
==========

  This completes the 6-phase roadmap. You now have:
  - Phase 1: Linear state machines
  - Phase 2: Conditional routing
  - Phase 3: Autonomous LLM agents
  - Phase 4: Concurrency (parallel + map-reduce)
  - Phase 5: Persistence (checkpoints + stores + interrupts)
  - Phase 6: Production resilience (retries, error handlers, introspection)

  You can now build production-grade LangGraph applications with
  full observability, fault tolerance, and human oversight.
"""
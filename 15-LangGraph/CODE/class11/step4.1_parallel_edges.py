"""
Phase 4 / Step 4.1: Parallel Edges (Fan-Out / Fan-In)

Problem from Phase 3:
  The graph executed nodes SEQUENTIALLY. Each node waited for the
  previous one to finish before it could start. Even with the LLM loop,
  the three nodes (classifies -> agent -> answer) ran one after another.

Solution:
  Route START to multiple nodes SIMULTANEOUSLY using multiple add_edge
  calls from START. LangGraph executes all fan-out nodes in parallel
  (concurrently) and automatically performs a Fan-In: it waits for ALL
  of them to complete before moving to the next node.

This is the difference between:
  Sequential (Phase 1-3):  task_1 (2s) -> task_2 (2s) -> task_3 (2s) = 6s
  Parallel (this step):    task_1 (2s)
                            task_2 (2s)   all start at the same time  = 2s
                            task_3 (2s)
                            -> combine = 2s total, not 6s
"""

import time
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel


class State(BaseModel):
    task_1_result: Annotated[str, lambda old, new: new] = ""
    task_2_result: Annotated[str, lambda old, new: new] = ""
    task_3_result: Annotated[str, lambda old, new: new] = ""
    combined: Annotated[str, lambda old, new: new] = ""


def task_1(state: State) -> dict:
    """Simulate a heavy task: translation (2 second delay)."""
    time.sleep(2)
    return {"task_1_result": "Translation done"}


def task_2(state: State) -> dict:
    """Simulate a heavy task: grammar check (2 second delay)."""
    time.sleep(2)
    return {"task_2_result": "Grammar check done"}


def task_3(state: State) -> dict:
    """Simulate a heavy task: historical accuracy (2 second delay)."""
    time.sleep(2)
    return {"task_3_result": "Historical accuracy checked"}


def combine(state: State) -> State:
    """Fan-In node: waits for all three parallel tasks, then combines."""
    state.combined = f"{state.task_1_result}, {state.task_2_result}, {state.task_3_result}"
    return state


def build_graph() -> StateGraph:
    builder = StateGraph(State)

    builder.add_node("task_1", task_1)
    builder.add_node("task_2", task_2)
    builder.add_node("task_3", task_3)
    builder.add_node("combine", combine)

    # Fan-Out: START routes to all three tasks SIMULTANEOUSLY
    builder.add_edge(START, "task_1")
    builder.add_edge(START, "task_2")
    builder.add_edge(START, "task_3")

    # Fan-In: all three tasks converge to combine
    builder.add_edge("task_1", "combine")
    builder.add_edge("task_2", "combine")
    builder.add_edge("task_3", "combine")

    builder.add_edge("combine", END)

    return builder.compile()


if __name__ == "__main__":
    app = build_graph()

    print("=" * 60)
    print("DEMONSTRATION: Parallel fan-out / fan-in")
    print("=" * 60)
    print()
    print("Three tasks each sleep for 2 seconds.")
    print("If they run in parallel, total time should be ~2s.")
    print("If they ran sequentially, total time would be ~6s.")
    print()

    start = time.time()
    result = app.invoke({"task_1_result": "", "task_2_result": "", "task_3_result": "", "combined": ""})
    elapsed = time.time() - start

    print(f"task_1_result:   {result['task_1_result']}")
    print(f"task_2_result:   {result['task_2_result']}")
    print(f"task_3_result:   {result['task_3_result']}")
    print(f"combined:        {result['combined']}")
    print()
    print(f"Total elapsed time: {elapsed:.1f} seconds")
    print(f"Expected (parallel): ~2 seconds")
    print(f"Expected (sequential): ~6 seconds")
    print()
    if elapsed < 4:
        print("=> SUCCESS: All three tasks ran in parallel!")
    else:
        print("=> FAILURE: Tasks ran sequentially.")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

HOW PARALLEL EDGES WORK IN LANGGRAPH
=====================================

  builder.add_edge(START, "task_1")
  builder.add_edge(START, "task_2")
  builder.add_edge(START, "task_3")

  These three calls create three OUTGOING edges from START.
  LangGraph treats this as a fan-out: all three nodes are
  marked as "ready" immediately. They execute CONCURRENTLY
  (in separate threads by default).

  The Fan-In is automatic: LangGraph does NOT route to "combine"
  until ALL three tasks have finished. This is what "join" semantics mean.

  You do NOT need to write any join logic -- LangGraph handles it.

WHY NODES RETURN DICTS (NOT State) IN PARALLEL
===============================================

  Each parallel task writes to its OWN field (task_1_result,
  task_2_result, task_3_result). If each node returned a full
  State object (state.task_1_result = "done"; return state),
  the reducers would conflict: all three write the full object,
  and only one survives.

  Instead, each node returns a PARTIAL dict:
    return {"task_1_result": "Translation done"}

  The reducer on task_1_result (lambda old, new: new) receives
  ONLY the key-value pair that the node returned. The other
  fields are untouched. This is how the three results merge:
    - task_1 returns {"task_1_result": "..."}
    - task_2 returns {"task_2_result": "..."}
    - task_3 returns {"task_3_result": "..."}
    - add_messages / reducers merge all three into one state

WHY Annotated[str, lambda old, new: new] IS REQUIRED
====================================================

  LangGraph's default channel type is "last_value": it rejects
  concurrent writes to the same key. When three nodes execute
  at the same time, each one writes to the state, and without
  a reducer the channel raises:
    InvalidUpdateError: Can receive only one value per step.
    Use an Annotated key to handle multiple values.

  The Annotated[str, lambda old, new: new] wrapper tells LangGraph:
  "If multiple values arrive for this key, use the reducer function
  to merge them." The lambda old, new: new means "take the newest
  value" (last-write-wins). For strings this is correct.

  For lists you would use operator.add (append) or add_messages.
  For counters you might use lambda old, new: old + new.

THE COMBINE NODE -- the Fan-In point
====================================

  All three task nodes route to "combine":
    builder.add_edge("task_1", "combine")
    builder.add_edge("task_2", "combine")
    builder.add_edge("task_3", "combine")

  LangGraph waits until all three tasks have completed, then
  routes to "combine". The combine node sees all three fields
  (task_1_result, task_2_result, task_3_result) populated in
  the State and synthesizes them into "combined".

  After combine writes "combined", the graph routes to END.

HOW LANGGRAPH EXECUTES NODES CONCURRENTLY
========================================

  LangGraph uses a thread pool by default. Each node runs in its
  own thread. The main loop:
    1. Finds all nodes whose inputs are ready.
    2. Submits them to the thread pool simultaneously.
    3. Blocks until ALL of them complete.
    4. Then finds the next set of ready nodes.

  In this example:
    - Round 1: task_1, task_2, task_3 all start at t=0
    - Round 2: all three finish at t=2, combine starts
    - Round 3: combine finishes, graph ends at t=2

  Total: ~2 seconds (not 6).

WHEN TO USE PARALLEL EDGES
==========================

  Use when:
    - You have independent tasks that do not depend on each other's output.
    - Each task is slow (API calls, heavy computation, simulated I/O).
    - You want to minimize total wall-clock time.

  Example use cases:
    - Translating a document into 3 languages simultaneously
    - Running 3 different LLM checks (safety, quality, sentiment)
    - Fetching data from 3 independent APIs

  Do NOT use when:
    - task_2 needs task_1's output -> use sequential edges
    - task_3 needs both task_1 and task_2 -> use parallel fan-out, then
      route both to a single downstream node (like "combine" here)

NEXT STEP
=========

  Step 4.2 covers DYNAMIC fan-out using the Send API, where the
  number of parallel tasks is not known at build time -- the
  orchestrator generates N sub-tasks at runtime and dispatches
  one worker per sub-task.
"""

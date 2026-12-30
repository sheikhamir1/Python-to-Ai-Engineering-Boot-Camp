"""
Phase 5 / Step 5.5: Time Travel (Replay, Fork & LLM Analysis)

Problem from Step 5.4:
  Stores and checkpointers give you persistence, but there is no
  way to inspect or navigate the checkpoint history. You cannot see
  what the state was at step N-1, or replay the graph from a past
  point, or branch into an alternative timeline with modified state.

Solution:
  Use the time-travel API:
    - app.get_state_history(config): list all checkpoints for a thread
    - app.invoke(None, checkpoint_config): replay from a past checkpoint
    - app.update_state(config, new_state, as_node="node_name"):
        fork into a new timeline with modified state

  Additionally, we integrate an LLM into each pipeline node so that
  the LLM-generated analysis is also checkpointed and can be
  inspected, forked, and replayed — demonstrating time travel on
  non-deterministic LLM output.

What problem it solves:
  Debugging (inspect past states), alternative exploration (fork and
  try a different path), and human-corrected retries (rewind and
  re-run with corrected input).

Key imports:
  - from langgraph.checkpoint.sqlite import SqliteSaver
      Required checkpointing layer that stores checkpoint history.

  - from langchain_google_genai import ChatGoogleGenerativeAI
      LLM used to generate analysis commentary at each pipeline step.

  - app.get_state_history(config)
      Returns a generator of CheckpointState objects, oldest first.

  - app.update_state(config, values, as_node="node_name")
      Forks the state: creates a new checkpoint with modified values
      as if `node_name` had just run. The next invoke() continues
      from this forked point.

  - To replay from a past checkpoint, pass its config to invoke():
      app.invoke(None, checkpoint_config_from_history)
"""

import os
import random

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "checkpoints5.db")


# ============================================================
# STEP 1: Define State Schema
# ============================================================
class State(BaseModel):
    """State for a counter pipeline that demonstrates time travel.

    Fields:
      - counter: a running counter (increments by random amount each node)
      - history: log of all operations performed
      - step: tracks which step we are on
      - analysis: LLM-generated commentary on the current pipeline state
    """
    counter: int = 0
    history: list = []
    step: int = 0
    analysis: str = ""


# ============================================================
# STEP 2: Define Nodes (with LLM Analysis)
# ============================================================
def node_a(state: State) -> State:
    """Node A: increments counter by a random amount, logs to history,
    and uses LLM to analyze the result."""
    increment = random.randint(1, 10)
    state.counter += increment
    state.step += 1
    state.history.append(f"Step {state.step}: node_a +{increment} -> counter={state.counter}")

    # LLM analysis of what just happened
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    prompt = HumanMessage(content=f"In a counter pipeline, node A added {increment} to the counter, bringing it to {state.counter}. What does this change mean? Give a one-sentence analysis.")
    response = llm.invoke([prompt])
    analysis = response.content
    if isinstance(analysis, list):
        analysis = " ".join(
            t.get("text", "") for t in analysis if isinstance(t, dict)
        )
    state.analysis = analysis

    print(f"  [node_a] +{increment} -> counter={state.counter}, step={state.step}")
    print(f"  [node_a] LLM analysis: {analysis}")
    return state


def node_b(state: State) -> State:
    """Node B: multiplies counter by 2, and uses LLM to analyze."""
    state.counter *= 2
    state.step += 1
    state.history.append(f"Step {state.step}: node_b *2 -> counter={state.counter}")

    # LLM analysis
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    prompt = HumanMessage(content=f"In a counter pipeline, node B multiplied the counter by 2, bringing it to {state.counter}. What does this change mean? Give a one-sentence analysis.")
    response = llm.invoke([prompt])
    analysis = response.content
    if isinstance(analysis, list):
        analysis = " ".join(
            t.get("text", "") for t in analysis if isinstance(t, dict)
        )
    state.analysis = analysis

    print(f"  [node_b] *2 -> counter={state.counter}, step={state.step}")
    print(f"  [node_b] LLM analysis: {analysis}")
    return state


def node_c(state: State) -> State:
    """Node C: subtracts 5, and uses LLM to analyze."""
    state.counter -= 5
    state.step += 1
    state.history.append(f"Step {state.step}: node_c -5 -> counter={state.counter}")

    # LLM analysis
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    prompt = HumanMessage(content=f"In a counter pipeline, node C subtracted 5 from the counter, bringing it to {state.counter}. What does this change mean? Give a one-sentence analysis.")
    response = llm.invoke([prompt])
    analysis = response.content
    if isinstance(analysis, list):
        analysis = " ".join(
            t.get("text", "") for t in analysis if isinstance(t, dict)
        )
    state.analysis = analysis

    print(f"  [node_c] -5 -> counter={state.counter}, step={state.step}")
    print(f"  [node_c] LLM analysis: {analysis}")
    return state


# ============================================================
# STEP 3: Build the Graph
# ============================================================
def build_graph(checkpointer) -> StateGraph:
    """Compile the pipeline graph with a checkpointer for time travel.

    Each node also uses an LLM to generate analysis commentary,
    which is stored in state.analysis and checkpointed alongside
    the counter.
    """
    builder = StateGraph(State)
    builder.add_node("node_a", node_a)
    builder.add_node("node_b", node_b)
    builder.add_node("node_c", node_c)

    builder.add_edge(START, "node_a")
    builder.add_edge("node_a", "node_b")
    builder.add_edge("node_b", "node_c")
    builder.add_edge("node_c", END)
    return builder.compile(checkpointer=checkpointer)


# ============================================================
# STEP 4: Run the Demo (Time Travel)
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("DEMONSTRATION: Time Travel (Replay, Fork & LLM Analysis)")
    print("=" * 60)
    print()

    random.seed(42)

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        checkpointer.setup()
        app = build_graph(checkpointer)

        thread_id = "timetravel_thread_1"
        config = {"configurable": {"thread_id": thread_id}}

        # --- Phase 1: Run the full pipeline ---
        print(">>> Phase 1: Running the full pipeline (A -> B -> C) with LLM")
        result1 = app.invoke(
            {"counter": 0, "history": [], "step": 0, "analysis": ""},
            config=config,
        )
        print(f"  Final counter: {result1['counter']}")
        print(f"  History: {result1['history']}")
        print(f"  LLM analysis (last): {result1['analysis']}")
        print()

        # --- Phase 2: Inspect the checkpoint history ---
        print(">>> Phase 2: Inspecting checkpoint history (including LLM analysis)")
        history = list(app.get_state_history(config))
        print(f"  Found {len(history)} checkpoints (newest first):")
        for i, state in enumerate(history):
            counter_val = state.values.get('counter')
            step_val = state.values.get('step')
            analysis_val = state.values.get('analysis', '')
            if analysis_val and len(analysis_val) > 100:
                analysis_preview = f"{analysis_val[:100]}..."
            else:
                analysis_preview = analysis_val or ""
            print(f"    [{i}] counter={counter_val}, "
                  f"step={step_val}, "
                  f"analysis=\"{analysis_preview}\"")
        print()

        # --- Phase 3: Fork from checkpoint AFTER node_a ---
        # History is newest-first: [final, after_c, after_b, after_a, input]
        print(">>> Phase 3: Forking from checkpoint after 'node_a'")
        print("  Injecting counter=999 and re-running from node_b with LLM")

        # history[2] is the checkpoint after node_a ran
        checkpoint_after_a = history[2]
        config_after_a = checkpoint_after_a.config

        # Fork: update the state as if node_a produced counter=999
        app.update_state(
            config_after_a,
            {"counter": 999, "step": 1,
             "history": ["Step 1: FORKED - counter set to 999"],
             "analysis": "FORKED: Counter was manually set to 999 for alternative timeline."},
            as_node="node_a",
        )
        print("  Fork created with counter=999")

        # Now continue from the fork (new checkpoint)
        result_forked = app.invoke(None, config=config)
        print(f"  Forked final counter: {result_forked['counter']}")
        print(f"  Forked history: {result_forked['history']}")
        print(f"  Forked LLM analysis (last): {result_forked['analysis']}")
        print()

        # --- Phase 4: Replay from the initial input checkpoint ---
        print(">>> Phase 4: Replaying from the input checkpoint")
        print("  Running the pipeline again from scratch with LLM")
        # history[-1] is the oldest checkpoint (initial input)
        checkpoint_input = history[-1]  # The initial input
        config_input = checkpoint_input.config

        # Replay: invoke with the input checkpoint config
        result_replay = app.invoke(None, config=config_input)
        print(f"  Replay final counter: {result_replay['counter']}")
        print(f"  Replay history: {result_replay['history']}")
        print(f"  Replay LLM analysis (last): {result_replay['analysis']}")
        print()

        # --- Phase 5: Compare timelines ---
        print(">>> Phase 5: Comparing timelines")
        print(f"  Original run:  counter={result1['counter']}")
        print(f"  Forked run:    counter={result_forked['counter']}")
        print(f"  Replay run:    counter={result_replay['counter']}")
        print()
        print("  Timeline comparison (LLM analysis):")
        print(f"  Original analysis: {result1['analysis']}")
        print(f"  Forked analysis:   {result_forked['analysis']}")
        print(f"  Replayed analysis: {result_replay['analysis']}")
        print()
        print("  The original used random.seed(42) increments.")
        print("  The fork started from counter=999 after node_a.")
        print("  The replay re-ran the same path as the original.")
        print()
        print("  Time travel lets you:")
        print("    1. Inspect any past checkpoint (get_state_history)")
        print("    2. Fork into alternative timelines (update_state)")
        print("    3. Replay from any checkpoint (invoke with old config)")
        print("    4. Inspect and compare LLM-generated content at each checkpoint")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

WHAT IS TIME TRAVEL?
====================

  Time travel allows you to navigate the checkpoint history of a
  graph execution. After every node runs, a checkpoint is saved.
  You can inspect these checkpoints, replay from any of them, or
  fork into alternative timelines with modified state.

  Three core operations:
    1. get_state_history(config) - list all checkpoints
    2. update_state(config, values, as_node) - fork/branch
    3. invoke(None, checkpoint_config) - replay from a checkpoint

  LLM INTEGRATION:
    When nodes use LLMs (non-deterministic), time travel lets you
    capture the LLM's response at each checkpoint. You can then:
      - Inspect what the LLM generated at each step
      - Fork and replace the LLM output with a human correction
      - Replay to see if the LLM generates different output
    This is invaluable for debugging agent behavior and iterating
    on LLM prompts.

GET_STATE_HISTORY
=================

  app.get_state_history(config) returns a list-like of
  CheckpointState objects, ordered from oldest to newest:

      history = list(app.get_state_history(config))

  Each CheckpointState has:
    - .config: the config dict to use for replay or fork
    - .values: the state at that checkpoint (including LLM output)
    - .next: the next node to run

  The list includes:
    - history[-1]: the final state
    - history[0]: the initial input

  Use this to find the checkpoint you want to fork or replay from.

UPDATE_STATE (FORKING)
======================

  app.update_state(config, values, as_node="node_name")

  Creates a "fork" -- a new checkpoint with modified state values.
  The `as_node` parameter specifies which node's output this
  represents (so the graph knows where to continue from).

  After calling update_state, the next invoke() with the same
  config will continue from the forked state, NOT the original.

  When using LLM, you can replace the LLM-generated analysis
  at any checkpoint by including it in the values:
      app.update_state(
          config_after_a,
          {"counter": 999, "analysis": "Human override: ..."},
          as_node="node_a"
      )

REPLAYING FROM A CHECKPOINT
===========================

  app.invoke(None, checkpoint_config)

  When you pass a checkpoint's config (from get_state_history) to
  invoke(), the graph REPLAYS the execution from that checkpoint.

  The graph does NOT create a new thread. It continues the same
  thread's history from that checkpoint.

  To start a completely new execution (new thread), use a different
  thread_id in the config.

  When using LLM, replaying from an earlier checkpoint will
  re-invoke the LLM, potentially generating different output.
  This is useful for testing LLM consistency or exploring
  different response paths.

WHEN TO USE TIME TRAVEL
=======================

  Use time travel when:
    - Debugging: inspect state at each checkpoint to find where
      something went wrong (including LLM outputs)
    - Alternative exploration: fork from a checkpoint, try a different
      path, and compare outcomes
    - Human-correction: rewind a failed agent run and try again
      with corrected input
    - Testing: replay the same conversation with different random seeds

  Do NOT use time travel when:
    - You only need simple persistence (use get_state / invoke)
    - Performance is critical (history lookup adds overhead)
    - You don't need to inspect past states

LLM + TIME TRAVEL PATTERN
=========================

  A powerful pattern when using LLMs with time travel:

  1. Run graph with thread_id="conversation_1"
  2. LLM responses are stored in checkpoints
  3. Use get_state_history to find a checkpoint where the LLM
     produced a suboptimal response
  4. Use update_state to replace the LLM output with a human
     correction, as if that node had produced the correct output
  5. invoke(None, config) to continue from the correction

  This lets you "edit" the LLM's past outputs and re-run the
  pipeline with corrected context.

NEXT STEPS
==========

  Step 5.6: Resilience (Retry, Error Handling, Idempotency)
  Step 6.1: Retry Policies and Error Handlers (advanced)
  Step 6.2: Execution Introspection (runtime)
"""
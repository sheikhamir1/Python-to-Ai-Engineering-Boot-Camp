"""
Phase 1 / Step 1.3: Distinct Input/Output Schemas & Private State

Two concepts, both about controlling what data flows where:

1. Input/Output Schemas:
   - Define separate input_schema and output_schema (subclasses of State)
   - The input_schema constrains what callers must provide at entry
   - The output_schema filters what gets returned at exit
   - Internal fields (scratch data, debug info) never leak to the caller

2. Private State (UntrackedValue):
   - Annotate fields with Annotated[type, UntrackedValue]
   - These fields are readable/writable during a run but NEVER checkpointed
   - If the graph resumes from a checkpoint, UntrackedValue fields start fresh
   - Perfect for temporary scratch data, debug traces, or transient flags
   - Layer it with output_schema for double protection: scratch never
     leaks to the user AND never bloats persisted checkpoints

No LLM. No branching. Still pure state management.
"""

from typing import Annotated

from langgraph.graph import StateGraph, START, END
from langgraph.channels import UntrackedValue
from pydantic import BaseModel


# ============================================================
# State schema — the FULL internal state (what nodes see)
# ============================================================

class State(BaseModel):
    query: str = ""            # input — the user's question
    answer: str = ""           # output — the final answer
    citations: list[str] = []  # output — sources used to build the answer
    # scratch is a private, internal-only field:
    #   - UntrackedValue: never checkpointed (resets on resume from checkpoint)
    #   - output_schema strips it from the final result anyway
    # Together: it exists only during this graph run, then disappears.
    scratch: Annotated[str, UntrackedValue] = ""


# ============================================================
# Input schema — constrains what invoke() must accept
# ============================================================

class InputSchema(BaseModel):
    query: str


# ============================================================
# Output schema — filters what invoke() returns to the caller
# ============================================================

class OutputSchema(BaseModel):
    answer: str
    citations: list[str]
    # 'query' and 'scratch' are deliberately omitted — they never leave the graph


# ============================================================
# Nodes — each reads and writes State, but only some fields matter
# ============================================================

def answer_node(state: State) -> State:
    """Node 1: 'answers' the query and populates internal scratch data."""
    state.answer = f"The answer to '{state.query}' is 42."
    state.citations = ["source_1.md", "source_2.md"]
    # scratch is internal-only — used for debugging but never returned
    state.scratch = f"[debug] node1 saw query length={len(state.query)}"
    return state


def finalize_node(state: State) -> State:
    """Node 2: cleans up — appends a citation note, updates scratch."""
    state.answer += " (verified)"
    state.scratch = f"[debug] node2 finalized answer, length={len(state.answer)}"
    return state


# ============================================================
# Graph builder — wires everything together
# ============================================================

def build_graph() -> StateGraph:
    # State is the FULL schema (all fields accessible to nodes)
    # input_schema constrains what callers must pass
    # output_schema filters what callers receive back
    builder = StateGraph(
        State,
        input_schema=InputSchema,
        output_schema=OutputSchema,
    )
    builder.add_node("answer", answer_node)
    builder.add_node("finalize", finalize_node)
    
    builder.add_edge(START, "answer")
    builder.add_edge("answer", "finalize")
    builder.add_edge("finalize", END)
    return builder.compile()


if __name__ == "__main__":
    app = build_graph()

    result = app.invoke({"query": "meaning of life"})
    print(f"Full result from invoke: {result}")
    print(f"Keys returned: {list(result.keys())}")
    print()
    print("Notice:")
    print("  - 'query' is accepted as input but NOT returned (stripped by output_schema)")
    print("  - 'scratch' is used internally but NOT returned (stripped by output_schema)")
    print("  - 'answer' and 'citations' ARE returned (specified in output_schema)")


# ============================================================
# EDUCATIONAL BONUS: Deep dive into UntrackedValue, input/output schemas,
# and how LangGraph + Pydantic work together
# ============================================================

"""
Q1: What is UntrackedValue and why does it exist?
-------------------------------------------------
When you use a checkpointer (Phase 5), LangGraph saves a snapshot of the
entire State to PostgreSQL after every super-step (after every node runs).
This is what enables resume-after-restart, human-in-the-loop interrupts,
and time-travel debugging.

But not every field in your State should be persisted. Consider:
  - Debug traces (e.g., "node1 saw query length=17")
  - Temporary computation intermediates
  - Non-serializable objects (file handles, DB connections)
  - Sensitive data that should never touch a database

UntrackedValue is LangGraph's solution. It is a special channel type that:
  - Stores a value in memory during the run (so nodes can read/write it)
  - NEVER writes that value to a checkpoint
  - RESETS to its default when the graph resumes from a previous checkpoint

Think of it as: "This field lives in RAM, not in Postgres."
Without it, every internal scratch field would bloat your checkpoints
and potentially leak sensitive data into your database.

Q2: When should I use UntrackedValue?
------------------------------------
Use UntrackedValue when:
  - The field is purely internal (debugging, tracing, intermediates)
  - You do NOT need it to survive a checkpoint/resume
  - You want to keep checkpoints lean and clean

Do NOT use it when:
  - The field contains data the next node needs to see (it persists across
    nodes within a single run, but NOT across checkpoints)
  - You need it for human-in-the-loop inspection (untracked values are
    invisible to get_state() because they are never checkpointed)

Q3: What is the relationship between UntrackedValue and OutputSchema?
--------------------------------------------------------------------
These are TWO INDEPENDENT mechanisms that solve DIFFERENT problems:

  OutputSchema controls: "What does the caller see when invoke() returns?"
    - If a field is not in OutputSchema, it is stripped from the return value
    - This is about API contract / data leakage to the caller

  UntrackedValue controls: "What gets persisted to the checkpointer?"
    - If a field is UntrackedValue, it is never written to Postgres
    - This is about checkpoint bloat / data persistence

You can have one without the other, but using both on the same field
provides defense-in-depth: the field never leaves the graph (OutputSchema)
AND never gets persisted (UntrackedValue). This is ideal for debug data.

Q4: Why does StateGraph take 3 schemas (State, input_schema, output_schema)?
----------------------------------------------------------------------------
LangGraph's StateGraph constructor accepts:
  - state_schema (positional, first arg):   The FULL internal state schema.
    This is what all nodes receive and return. Every field in here is a
    channel that flows between nodes.

  - input_schema (keyword):  A subset of fields that the caller MUST
    provide at entry. LangGraph validates the invoke() input against this.
    Fields with defaults in State do NOT need to be here.

  - output_schema (keyword): A subset of fields that the caller RECEIVES
    at exit. LangGraph filters the final state through this schema,
    stripping anything not listed.

This is a NATIVE LangGraph feature -- LangGraph builds the channel graph
from the full State, then uses input_schema to gate the entry and
output_schema to filter the exit. You do NOT need to write validation
code yourself.

Q5: How does Pydantic fit into all this?
-----------------------------------------
Pydantic BaseModel serves THREE roles in this file:

  1. Runtime validation: When you call app.invoke({"query": "life"}),
     Pydantic validates that "query" is a string. If you pass
     {"query": 123}, you get a ValidationError before the graph runs.

  2. Field defaults: The State BaseModel defines default values
     (query="", answer="", etc.) so the caller only needs to provide
     the required fields (just "query" via InputSchema).

  3. JSON schema generation: LangGraph uses Pydantic's model_json_schema()
     under the hood to build the input/output validation schemas that
     guard the graph's entry and exit points.

KEY DISTINCTION:
  - Pydantic validates and serializes. It ensures data is the right type
    and shape.
  - LangGraph controls the FLOW of data. It decides which channels get
    updated, which reducers merge values, which fields are checkpointed,
    and which fields leave the graph.

Pydantic is the contract validator. LangGraph is the data flow controller.
They work together: Pydantic catches type errors at the boundary,
LangGraph orchestrates the journey in between.
"""

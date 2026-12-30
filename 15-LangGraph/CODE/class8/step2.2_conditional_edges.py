"""
Phase 2 / Step 2.2: Conditional Edges (`add_conditional_edges`)

Problem from Step 2.1:
  The `Command` primitive combines routing + state update in ONE return.
  This is great for simple decisions, but when routing logic is complex,
  mixing it with state updates makes the node hard to read and test.

Solution:
  `add_conditional_edges(source, path_func, path_map)` separates concerns:
    1. The node returns a normal dict/State (just data, no routing).
    2. A SEPARATE, pure routing function inspects the state and
       returns the name of the next node.
    3. `path_map` maps the routing function's return value to actual node names.

This is the second way to branch in LangGraph. Both Command and
`add_conditional_edges` achieve the same end result (dynamic routing).
The difference is architectural: inline vs. separated.

DEMONSTRATION
=============
  classify_node:  Classifies a topic as "coding" or "math" (writes to state)
  route_decision: Pure function that reads state["category"] and routes
  coding_agent:   Handles coding questions
  math_agent:     Handles math questions
"""

import random
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel


# ============================================================
# State -- holds the topic, its category, and the answer
# ============================================================

class State(BaseModel):
    topic: str = ""         # INPUT  -- what the user asks about
    category: str = ""      # filled by classify_node ("coding" or "math")
    answer: str = ""        # filled by the specialized agent node


# ============================================================
# Node: the classifier -- just writes data, no routing
# ============================================================

TOPICS = {
    "coding": ["python", "javascript", "react", "docker", "django", "fastapi"],
    "math":   ["derivative", "integral", "quadratic", "matrix", "probability"],
}


def classify_node(state: State) -> State:
    """Node 1: Classifies the topic into a category.

    This node ONLY writes data to the state. It does NOT decide
    where to route next. That separation is the whole point of
    `add_conditional_edges`.

    Returns a plain dict (or State). No Command, no goto.
    """
    lower = state.topic.lower()
    if any(kw in lower for kw in TOPICS["coding"]):
        state.category = "coding"
    elif any(kw in lower for kw in TOPICS["math"]):
        state.category = "math"
    else:
        # Unknown topic -- default to coding
        state.category = "coding"
    return state


# ============================================================
# Node: the routing function -- pure, inspects state, returns next node
# ============================================================

def route_decision(state: State) -> str:
    """Pure function: inspect the state, return the next node name.

    This is a SEPARATE function from the node. It:
      1. Reads state.category (which classify_node just set)
      2. Returns a STRING key that path_map will translate to a node name

    Because this is a pure function, you can unit-test it in isolation:
      route_decision(State(category="math"))  ->  "math"
      route_decision(State(category="coding")) ->  "coding"
    """
    return state.category


# ============================================================
# Nodes: specialized handlers per category
# ============================================================

def coding_agent(state: State) -> State:
    """Node 2a: Handles coding-related topics."""
    state.answer = f"To learn '{state.topic}', start with the official docs."
    return state


def math_agent(state: State) -> State:
    """Node 2b: Handles math-related topics."""
    state.answer = f"The topic '{state.topic}' involves mathematical reasoning."
    return state


# ============================================================
# Graph builder -- wires it all together
# ============================================================

def build_graph() -> StateGraph:
    builder = StateGraph(State)

    builder.add_node("classify", classify_node)
    builder.add_node("coding_agent", coding_agent)
    builder.add_node("math_agent", math_agent)

    builder.add_edge(START, "classify")

    # --- The conditional edge ---
    # After "classify" finishes, LangGraph calls route_decision(state).
    # route_decision returns "coding" or "math".
    # path_map translates: "coding" -> "coding_agent", "math" -> "math_agent"
    # If route_decision returned "END", the graph would stop.
    builder.add_conditional_edges(
        source="classify",
        path=route_decision,
        path_map={"coding": "coding_agent", "math": "math_agent"},
    )

    builder.add_edge("coding_agent", END)
    builder.add_edge("math_agent", END)

    return builder.compile()


# ============================================================
# Main -- runs the graph with several topics
# ============================================================

if __name__ == "__main__":
    random.seed(42)
    app = build_graph()

    print("=" * 60)
    print("DEMONSTRATION: Conditional edges (add_conditional_edges)")
    print("=" * 60)
    print()

    test_topics = [
        "How do I use React hooks?",
        "How do I solve this quadratic equation?",
        "What is Docker and how does it work?",
        "Can you explain the derivative of sin(x)?",
        "How to deploy a FastAPI app?",
        "What is the integral of x squared?",
    ]

    for topic in test_topics:
        result = app.invoke({"topic": topic})
        category = "math" if "math" in result["answer"].lower() else "coding"
        print(f"  Topic: {topic}")
        print(f"    -> category: {result['category']}")
        print(f"    -> routed to: {result['category']}_agent")
        print(f"    -> answer: {result['answer']}")
        print()


"""
THE add_conditional_edges API
==============================

  add_conditional_edges(source, path, path_map=None)

    source:    The node whose OUTPUT triggers routing. After `source`
               finishes, LangGraph calls `path` to decide where to go.

    path:      A pure function: (State) -> str | list[str]
               It inspects the state and returns the next node name(s).
               Returning "END" terminates the graph.

    path_map:  Optional dict mapping path's return value -> actual node name.
               If omitted, `path` must return the actual node name directly.

Example with path_map:
    path_func returns "coding" or "math"
    path_map = {"coding": "coding_agent", "math": "math_agent"}
    LangGraph routes: coding -> coding_agent node, math -> math_agent node

Example without path_map:
    path_func returns "coding_agent" or "math_agent" directly
    No path_map needed -- the return value IS the node name.


COMMAND vs add_conditional_edges -- when to use which
======================================================

  Command (Step 2.1):
    - Node returns Command(update=..., goto="next")
    - Routing + state update happen TOGETHER
    - Best when: the node already knows its decision (e.g., an LLM
      that decides to call a tool or respond directly)
    - Example: LLM node returns goto=tool_node if tool call needed

  add_conditional_edges (this step):
    - Node returns plain dict. A separate function decides routing.
    - Routing logic is PURE and TESTABLE in isolation
    - Best when: routing depends on multiple state fields, or you want
      to keep node logic clean and routing logic explicit
    - Example: a classifier node tags a query, a separate function
      maps tags to specialized agent nodes

Rule of thumb:
  - Use Command when the node itself is the decision-maker
  - Use add_conditional_edges when you want to SEPARATE routing from logic
  - Never mix both from the same node

"""
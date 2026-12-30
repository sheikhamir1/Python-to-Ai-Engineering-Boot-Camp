"""
Phase 2 / Step 2.1: Dynamic Routing (The `Command` Primitive)

Problem from Phase 1:
  All edges were STATIC (`add_edge(START, "node_a")`). The path was
  hardcoded at graph-build time. You could NOT change the route based
  on what happened inside a node.

Solution:
  Use `Command(update=..., goto=...)` inside a node. Instead of returning
  a plain dict/State, the node returns a Command that says:
    1. `update`  -- what state changes to apply
    2. `goto`    -- which node to visit next (the dynamic hop)

This is the moment LangGraph becomes an AGENT (not just a pipeline).
The graph can now make decisions and change its own path mid-run.

No LLM yet -- we still use a random number to decide the route.

"""

import random

from langgraph.graph import StateGraph, START, END
from langgraph.types import Command
from pydantic import BaseModel


# ============================================================
# State -- holds the data that flows between nodes
# ============================================================

class State(BaseModel):
    counter: int = 0
    path: list[str] = []  # track which nodes we visited (demonstration only)


# ============================================================
# Node: the router -- generates a random number and decides
# ============================================================

def router_node(state: State) -> Command:
    """Node 1: Generates a random number and routes based on parity.

    Instead of returning a dict, this node returns a `Command`.
    The Command has two parts:
      - `update`: state changes to apply (counter += 1, log visited node)
      - `goto`:   which node to visit next ("even_node" or "odd_node")

    This is the KEY difference from Phase 1. The routing decision
    happens INSIDE the node, not in hardcoded edges.

    Parameters of Command used here:
      - update=dict: Merges into state via the field's reducer.
        Since 'counter' and 'path' have no reducer, they are OVERWRITTEN
        with these values. For 'path' we pass the full accumulated list.
      - goto=str: The name of the next node. LangGraph follows this
        at runtime instead of using a static edge.
    """
    number = random.randint(1, 100)
    print(f"random Number: {number}")
    
    state.counter += 1
    state.path.append("router")

    if number % 2 == 0:
        # Even number -> route to the "even" handler
        return Command(
            update={"counter": state.counter, "path": state.path},
            goto="even_node",
        )
    else:
        # Odd number -> route to the "odd" handler
        return Command(
            update={"counter": state.counter, "path": state.path},
            goto="odd_node",
        )


# ============================================================
# Node: even handler
# ============================================================

def even_node(state: State) -> State:
    """Node 2a: Handles even numbers. Adds 10 to counter, logs the visit."""
    state.counter += 10
    state.path.append("even_node")
    return state


# ============================================================
# Node: odd handler
# ============================================================

def odd_node(state: State) -> State:
    """Node 2b: Handles odd numbers. Adds 20 to counter, logs the visit."""
    state.counter += 20
    state.path.append("odd_node")
    return state


# ============================================================
# Graph builder
# ============================================================

def build_graph() -> StateGraph:
    builder = StateGraph(State)

    builder.add_node("router_node", router_node)
    builder.add_node("even_node", even_node)
    builder.add_node("odd_node", odd_node)

    # Only START and END are wired statically.
    # The router_node -> even_node / odd_node routing is
    # handled DYNAMICALLY by the Command's `goto` parameter.
    builder.add_edge(START, "router_node")
    builder.add_edge("even_node", END)
    builder.add_edge("odd_node", END)

    return builder.compile()


# ============================================================
# Main -- runs the graph 5 times to show different paths
# ============================================================

if __name__ == "__main__":
    # Use a fixed seed so the output is deterministic and readable.
    random.seed(42)

    app = build_graph()

    print("=" * 60)
    print("DEMONSTRATION: Command primitive (dynamic routing)")
    print("=" * 60)
    print()
    print("Each run calls router_node, which generates a random")
    print("number and routes to either even_node or odd_node.")
    print("The path changes depending on the random number.")
    print()

    for i in range(5):
        # Re-seed for variety within the demo (seed 42 gives mixed parities)
        random.seed(42 + i)
        result = app.invoke({"counter": 0, "path": []})
        parity = "even" if "even_node" in result["path"] else "odd"
        print(f"  Run {i+1}: counter={result['counter']}, "
              f"path={result['path']}, "
              f"--> routed to {parity} branch")


"""

THE COMMAND PRIMITIVE -- full reference
========================================

`Command` is imported from `langgraph.types`. It has 4 parameters:

  1. `goto` (required for routing):
      Controls WHERE the graph goes next. Accepts:
        - A single node name (str):  goto="even_node"
        - A list of node names:       goto=["node_a", "node_b"]  (parallel fan-out)
        - A Send object:              goto=Send("node_a", {"counter": 5})
        - A list of Send objects:     goto=[Send(...), Send(...)]  (dynamic map-reduce)
        - Empty tuple () default:     stays at the current node (rare)

  2. `update` (optional):
      The state changes to apply BEFORE moving to the next node.
      Accepts the same forms as a node's return value:
        - A dict:     update={"counter": 5, "path": [...]}
        - A list of (key, value) tuples:  update=[("counter", 5), ("path", [...])]
        - A Pydantic model:  update=State(counter=5)
        - Any single value (becomes __root__):  update=5

  3. `graph` (optional, default None):
      Where to send the command:
        - None:             current graph (default)
        - Command.PARENT:   closest parent graph (for subgraphs, Phase 5.3)

  4. `resume` (optional, for interrupt/resume):
      Used with `interrupt()` to resume a paused node. Covered in Step 5.2.


HOW COMMAND WORKS -- step by step
==================================

  1. router_node() executes with the current state.
  2. Inside, it calls random.randint(1, 100) and checks parity.
  3. Instead of returning a dict, it returns Command(update=..., goto="even_node").
  4. LangGraph applies the `update` to the state (merges via reducers).
  5. LangGraph looks at `goto` and routes to "even_node" (NOT via static edges).
  6. even_node() executes with the UPDATED state.
  7. even_node returns a plain dict -- LangGraph routes to END (static edge).

The critical difference from Phase 1: in Step 1.1, the router had NO WAY to
decide "go to even_node vs odd_node" -- the path was fixed at build time.
Now the router_node itself makes the decision at runtime.


COMMAND VS add_conditional_edges -- two ways to branch
======================================================

  Command (this step):
    - Routing decision + state update happen TOGETHER in one return.
    - The node returns Command(update=..., goto="next_node").
    - Best when: the node's return value already contains the logic
      for both updating state AND choosing the next hop.
    - Example: an LLM node that returns "goto=tool_node" if it decided
      to call a tool, or "goto=END" if it decided to stop.

  add_conditional_edges (Step 2.2):
    - Routing decision is SEPARATED from the node's return.
    - The node returns a plain dict/update. A SEPARATE function
      inspects the state and returns the next node name.
    - Best when: routing logic is complex or pure-function-based,
      and you want to keep node logic clean (return data, decide elsewhere).
    - Example: a classifier node returns a "category" field, then
      a separate routing function maps category -> specialized node.

Rule of thumb:
  - Use Command when the node itself knows what to do next.
  - Use add_conditional_edges when you want to separate data from routing.
  - Never mix both from the same node -- LangGraph docs warn this
    causes ambiguous execution paths. 
"""
"""
Phase 4 / Step 4.2: Dynamic Fan-Out & Map-Reduce (Send API)

Problem from Step 4.1:
  Parallel edges were STATIC. You had to know the 3 tasks at
  graph-build time: add_edge(START, "task_1"), add_edge(START, "task_2"),
  add_edge(START, "task_3"). The number of parallel nodes was fixed.

Solution:
  Use the `Send` API inside a routing function. Instead of returning
  a single node name (like Step 4.1's static edges), the routing
  function returns a LIST of Send objects. Each Send is a tuple of:
    (node_name, partial_state)

  The orchestrator generates N sub-tasks at runtime (e.g., N numbers
  to square), and the Send API fans out one worker per sub-task.
  All workers write to a shared Annotated[list, operator.add] field.

What problem it solves:
  You don't know at build time how many parallel tasks you need.
  The orchestrator decides dynamically, and the Send API creates
  the right number of parallel workers on the fly.

Key imports:
  - from langgraph.types import Send
      The Send class. You construct it as Send("node_name", {"key": value}).
      It tells LangGraph: "run 'node_name' with this partial state."

  - operator.add (via `import operator`)
      The reducer for the shared results list. Each worker appends
      its output. operator.add concatenates the old list with the new
      list. This is the same reducer from Phase 1 Step 1.2.
"""

import operator
import random
from typing import Annotated

from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from pydantic import BaseModel


class State(BaseModel):
    # The orchestrator generates this list at runtime.
    # Each value is one sub-task (a number to square).
    numbers: list[int] = []
    # Workers append their squared result here.
    # operator.add concatenates: old_list + [new_item]
    results: Annotated[list[int], operator.add] = []


def orchestrator(state: State) -> State:
    """Node 1: Generates N random numbers to square.

    This node runs ONCE at the start. It creates a dynamic list
    of numbers. The length of this list determines how many
    parallel workers will be spawned -- and this length is NOT
    known until runtime.
    """
    count = random.randint(3, 8)
    state.numbers = [random.randint(1, 20) for _ in range(count)]
    return state


def square_worker(state: State) -> dict:
    """Worker node: squares one number and appends the result.

    This node runs N times in parallel (once per Send). Each invocation
    receives a partial state (as a dict) with one number in the
    'numbers' field. It computes n*n and returns it in the results list.

    Note: when invoked via Send, the partial state arrives as a dict,
    not a full State object. We handle both cases.
    """
    if isinstance(state, dict):
        numbers = state.get("numbers", [])
    else:
        numbers = state.numbers
    number = numbers[0] if numbers else 0
    return {"results": [number ** 2]}


def route_to_workers(state: State) -> list:
    """Routing function: returns a Send for each number to square.

    Instead of returning a node name (str), this function returns
    a LIST of Send objects. Each Send tells LangGraph to run
    "square_worker" with a partial state containing ONE number.

    This is the DYNAMIC part: the list length changes every run.
    """
    sends = []
    for number in state.numbers:
        sends.append(Send("square_worker", {"numbers": [number]}))
    return sends


def build_graph() -> StateGraph:
    builder = StateGraph(State)

    builder.add_node("orchestrator", orchestrator)
    builder.add_node("square_worker", square_worker)

    builder.add_edge(START, "orchestrator")

    # --- The dynamic fan-out ---
    # After orchestrator finishes, LangGraph calls route_to_workers.
    # It returns a list of Send objects -- one per number in state.numbers.
    # Each Send triggers a parallel invocation of square_worker
    # with a partial state containing one number.
    builder.add_conditional_edges("orchestrator", route_to_workers)

    # After all workers finish, the results list is complete.
    # Route to END to finish.
    builder.add_edge("square_worker", END)

    return builder.compile()


if __name__ == "__main__":
    # random.seed(42)
    app = build_graph()

    print("=" * 60)
    print("DEMONSTRATION: Dynamic fan-out via Send API (map-reduce)")
    print("=" * 60)
    print()

    start = __import__("time").time()
    result = app.invoke({"numbers": [], "results": []})
    elapsed = __import__("time").time() - start

    numbers = result["numbers"] if isinstance(result, dict) else result.numbers
    results = result["results"] if isinstance(result, dict) else result.results

    print(f"Orchestrator generated {len(numbers)} numbers: {numbers}")
    print(f"Squared results: {results}")
    print()
    print(f"Sum of squares: {sum(results)}")
    print(f"Expected (verification): {sum(n**2 for n in numbers)}")
    print(f"Total elapsed: {elapsed:.2f}s (all workers ran in parallel)")
    print()

    # Verify all results are present
    expected = sorted(n ** 2 for n in numbers)
    actual = sorted(results)
    if expected == actual:
        print(f"=> SUCCESS: All {len(numbers)} squares computed correctly!")
    else:
        print(f"=> FAILURE: Missing or incorrect results.")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

THE Send API -- how dynamic fan-out replaces static edges
=========================================================

  Step 4.1 (static):
    builder.add_edge(START, "task_1")
    builder.add_edge(START, "task_2")
    builder.add_edge(START, "task_3")
    # Fixed at build time. Always 3 tasks.

  Step 4.2 (dynamic):
    def route_to_workers(state):
        return [Send("square_worker", {"numbers": [n]}) for n in state.numbers]
    builder.add_conditional_edges("orchestrator", route_to_workers)
    # The list length is determined at RUNTIME by state.numbers.

  Send has two parameters:
    - node (str):  the name of the node to invoke
    - arg (Any):   the partial state to send to that node

  Each Send in the returned list becomes a separate parallel task.
  LangGraph fans them all out, waits for all to finish, then
  proceeds to the next node.

WHY Send TAKES a PARTIAL STATE (not the full State)
====================================================

  The Send's `arg` is a dict, NOT a full State object:
    Send("square_worker", {"numbers": [5]})

  This tells LangGraph: "Create a new execution context for
  square_worker where state['numbers'] = [5]". The other fields
  (results) get their defaults.

  Why partial? Because each worker needs DIFFERENT input.
  Worker 1 gets number=3, Worker 2 gets number=7, etc.
  If they all got the full state (with all numbers), they would
  each process all numbers -- defeating the purpose of parallelization.

THE Annotated[list, operator.add] REDUCER -- accumulation
==========================================================

  results: Annotated[list[int], operator.add]

  The orchestrator starts with results = [].
  Each worker returns results=[n**2] (a list with one item).
  The operator.add reducer does:
    old_list + new_list
  So:
    [] + [9]  -> [9]
    [9] + [49] -> [9, 49]
    [9, 49] + [16] -> [9, 49, 16]
    etc.

  The order of appends is non-deterministic (depends on which
  worker finishes first), but the final list always contains
  ALL results. This is why the demo sorts before comparing.

  For ordered results, you would need each worker to include
  an index in its return, then sort by index in the combine node.

HOW LANGGRAPH KNOWS to WAIT for all Sends
=========================================

  When route_to_workers returns [Send(...), Send(...), Send(...)],
  LangGraph creates 3 parallel tasks. The graph does NOT proceed
  past these tasks until ALL 3 have completed.

  The edge builder.add_edge("square_worker", END) means:
  "After square_worker finishes (for each parallel invocation),
   proceed to END."

  Since square_worker is fan-out (3 invocations), END is only
  reached after all 3 finish. This is the Fan-In.

MAP-REDUCE PARALLELISM
======================

  This pattern is a map-reduce:
    - MAP: orchestrator generates N numbers, route_to_workers
      dispatches N parallel square_worker invocations
    - REDUCE: all results accumulate in the shared `results`
      list via the operator.add reducer

  The "reduce" happened implicitly here (just concatenation).
  In Step 5.5 and beyond, we will see explicit reduce nodes
  that aggregate, filter, and synthesize worker outputs.

TIMING MEASUREMENT
==================

  The elapsed time is typically ~0.01s because these are
  in-memory operations. In a real scenario with real I/O
  (API calls, DB queries), you would see genuine parallelism:
    3 API calls * 2s each = 6s sequential, ~2s parallel.

WHEN TO USE Send API
====================

  Use when:
    - The number of parallel tasks is NOT known at build time
    - Each task gets different input data
    - Tasks write to a shared list/accumulator

  Example use cases:
    - Research agent: "Research these N topics" -- N varies per query
    - Content generation: "Generate 3 headlines" -- count decided at runtime
    - Data processing: "Validate these N rows" -- row count is dynamic

  Do NOT use when:
    - You know the exact tasks at build time -> use static parallel edges (Step 4.1)
    - Tasks depend on each other's output -> use sequential edges
"""

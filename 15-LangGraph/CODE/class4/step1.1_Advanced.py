"""
Phase 1 / Step 1.1 (Advanced): Multi-Field Linear Pipeline

Levels up from step1_base_engine.py by chaining 4 nodes
that each transform a different field of the State.
Still 100% sequential — no branching, no reducers, no LLM.
"""
import time
from langgraph.graph import StateGraph , START , END
from pydantic import BaseModel

class myState(BaseModel):
    counter : int
    elapsed : float = 0.0
    status : str = ""
    message: str = ""


def step_counter(state:myState) -> myState:
    state.counter += 1
    return state

def time_block(state:myState) -> myState:
    start = time.perf_counter()
    time.sleep(0.1)
    state.elapsed = time.perf_counter() - start

def set_status(state:myState) -> myState:
    if state.counter >= 3:
        state.status = "Complete"
    else:
        state.status = "Running"
    return state

def compose_message(state:myState) -> myState:
    state.message = (
        f"Counter is {state.counter}, "
        f"Blocked For {state.elapsed:.4f}s, "
        f"Status={state.status}, "
        )
    return state


def build_Graph() -> StateGraph:
    Graph = StateGraph(myState)

    Graph.add_node("step_counter", step_counter)
    Graph.add_node("time_block", time_block)
    Graph.add_node("set_status", set_status)
    Graph.add_node("compose_message", compose_message)

    Graph.add_edge(START, "step_counter")
    Graph.add_edge("step_counter", "time_block")
    Graph.add_edge("time_block", "set_status")
    Graph.add_edge("set_status", "compose_message")
    Graph.add_edge("compose_message", END)

    return Graph.compile()

if __name__ == "__main__":
    app = build_Graph()
    result = app.invoke({
        "counter":0
    })

    print(result)

"""
Phase 1 / setp 1.1: The Base Engine
    - State (Pydantic Basemodel =  schema)
    - Node  (Python function that mutates the State)
    - Edge  (add_edge Start -> node_a -> END)

"""
from langgraph.graph import StateGraph, START , END
from pydantic import BaseModel

class State(BaseModel):
    counter: int

def node_a(state:State) -> State:
    state.counter += 1
    return state

def build_graph() -> StateGraph:
    builder = StateGraph(State)
    builder.add_node("node_a", node_a)

    builder.add_edge(START, "node_a")
    builder.add_edge("node_a", END)
    return builder.compile()


if __name__ == "__main__":
    app = build_graph()
    result = app.invoke({"counter": 3}) 
    print(result)



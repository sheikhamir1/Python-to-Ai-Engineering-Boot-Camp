"""Category 2 - Workflow Patterns (Graph API).

Demonstrates the five canonical LLM workflow patterns from the LangGraph docs:

1. Prompt chaining (outline -> draft -> polish, with a quality gate)
2. Parallelization (joke / story / poem fan-out + aggregate)
3. Routing (classify request -> story / joke / poem)
4. Orchestrator-worker (plan sections -> workers -> synthesize)
5. Evaluator-optimizer (generate joke -> grade -> regenerate loop)

Each pattern is exposed as a factory ``build_*`` so the backend/MCP/UI can invoke
the one the user selects. All use Gemini 3.1 Flash Lite.


langGraph -> Mechanisms 

Nodes -> Perform Individual Operations
Edges -> Define Transition Between Nodes
Conditional Edges -> Decide which node Execute Next
State -> Share Infomation between The Nodes
Send -> Dynamically Dispatch Tasks with custom Inputs

Documents = ['doc1' , 'doc2', 'doc3', 'doc4', 'doc5'] -> summarize

doc1 -> doc2 -> doc3 -> doc4 -> doc5 = Answer

     -> doc1
     -> doc2 
Send -> doc3
     -> doc4
     -> doc5

"""

from __future__ import annotations

import os
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.constants import Send
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command
from pydantic import BaseModel, Field

load_dotenv(__import__("pathlib").Path(__file__).resolve().parents[2] / ".env")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
llm = ChatGoogleGenerativeAI(model=GEMINI_MODEL, temperature=0.7)


# ---------------------------------------------------------------------------
# 1. Prompt chaining
# ---------------------------------------------------------------------------
class ChainState(TypedDict):
    topic: str
    outline: str
    draft: str
    final: str
    messages: Annotated[list, add_messages]


def outline_node(state: ChainState) -> dict:
    outline = llm.invoke(f"Write a short outline for an essay about: {state['topic']}").content
    if isinstance(outline, list):
        outline = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in outline)
    return {"outline": outline, "messages": [HumanMessage(content=f"Outline: {outline}")]}


def draft_node(state: ChainState) -> dict:
    draft = llm.invoke(f"Write a short essay draft following this outline:\n{state['outline']}").content
    if isinstance(draft, list):
        draft = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in draft)
    return {"draft": draft}


def polish_node(state: ChainState) -> dict:
    final = llm.invoke(f"Polish and improve this draft:\n{state['draft']}").content
    if isinstance(final, list):
        final = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in final)
    return {"final": final}


def build_prompt_chain():
    g = StateGraph(ChainState)
    g.add_node("outline", outline_node)
    g.add_node("draft", draft_node)
    g.add_node("polish", polish_node)

    g.add_edge(START, "outline")
    g.add_edge("outline", "draft")
    g.add_edge("draft", "polish")
    g.add_edge("polish", END)
    return g.compile(checkpointer=InMemorySaver())


# ---------------------------------------------------------------------------
# 2. Parallelization
# ---------------------------------------------------------------------------
class ParallelState(TypedDict):
    topic: str
    joke: str
    story: str
    poem: str
    combined: str


def joke_node(state: ParallelState) -> dict:
    t = llm.invoke(f"Write a short joke about {state['topic']}").content
    if isinstance(t, list):
        t = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in t)
    return {"joke": t}


def story_node(state: ParallelState) -> dict:
    t = llm.invoke(f"Write a 2-sentence story about {state['topic']}").content
    if isinstance(t, list):
        t = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in t)
    return {"story": t}


def poem_node(state: ParallelState) -> dict:
    t = llm.invoke(f"Write a 2-line poem about {state['topic']}").content
    if isinstance(t, list):
        t = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in t)
    return {"poem": t}


def aggregate_node(state: ParallelState) -> dict:
    return {"combined": f"JOKE:\n{state['joke']}\n\nSTORY:\n{state['story']}\n\nPOEM:\n{state['poem']}"}


def build_parallel():
    g = StateGraph(ParallelState)
    g.add_node("joke", joke_node)
    g.add_node("story", story_node)
    g.add_node("poem", poem_node)
    g.add_node("aggregate", aggregate_node)
    
    g.add_edge(START, "joke")
    g.add_edge(START, "story")
    g.add_edge(START, "poem")
    g.add_edge("joke", "aggregate")
    g.add_edge("story", "aggregate")
    g.add_edge("poem", "aggregate")
    g.add_edge("aggregate", END)
    return g.compile(checkpointer=InMemorySaver())


# ---------------------------------------------------------------------------
# 3. Routing
# ---------------------------------------------------------------------------
class RouteState(TypedDict):
    request: str
    route: str
    output: str


class RouteDecision(BaseModel):
    route: str = Field(description="One of: story, joke, poem")


def classify_route(state: RouteState) -> dict:
    d = llm.with_structured_output(RouteDecision).invoke(
        f"Classify this request as story, joke, or poem: {state['request']}"
    )
    return {"route": d.route}


def story_handler(state: RouteState) -> dict:
    t = llm.invoke(f"Write a short story about: {state['request']}").content
    if isinstance(t, list):
        t = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in t)
    return {"output": t}


def joke_handler(state: RouteState) -> dict:
    t = llm.invoke(f"Write a joke about: {state['request']}").content
    if isinstance(t, list):
        t = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in t)
    return {"output": t}


def poem_handler(state: RouteState) -> dict:
    t = llm.invoke(f"Write a poem about: {state['request']}").content
    if isinstance(t, list):
        t = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in t)
    return {"output": t}


def route_edge(state: RouteState) -> str:
    return state["route"]


def build_router():
    g = StateGraph(RouteState)
    g.add_node("classify", classify_route)
    g.add_node("story", story_handler)
    g.add_node("joke", joke_handler)
    g.add_node("poem", poem_handler)

    g.add_edge(START, "classify")
    g.add_conditional_edges("classify", route_edge, {"story": "story", "joke": "joke", "poem": "poem"})
    g.add_edge("story", END)
    g.add_edge("joke", END)
    g.add_edge("poem", END)
    return g.compile(checkpointer=InMemorySaver())


# ---------------------------------------------------------------------------
# 4. Orchestrator-worker (Send-based map-reduce)
# ---------------------------------------------------------------------------
class OrchState(TypedDict):
    topic: str
    sections: list[str]
    section_outputs: Annotated[list[str], lambda a, b: a + b]
    final_report: str


class Plan(BaseModel):
    sections: list[str] = Field(description="List of section titles for the report")


def plan_node(state: OrchState) -> dict:
    plan = llm.with_structured_output(Plan).invoke(f"Break the topic '{state['topic']}' into 3 report sections. Return section titles.")
    return {"sections": plan.sections}


def worker_node(state: dict) -> dict:
    section = state["section"]
    content = llm.invoke(f"Write a short paragraph for the report section: {section} (topic: {state['topic']})").content
    if isinstance(content, list):
        content = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in content)
    return {"section_outputs": [f"## {section}\n{content}"]}


def fan_out(state: OrchState):
    return [Send("worker", {"section": s, "topic": state["topic"]}) for s in state["sections"]]


def synthesize_node(state: OrchState) -> dict:
    body = "\n\n".join(state.get("section_outputs", []))
    return {"final_report": body}


def build_orchestrator():
    g = StateGraph(OrchState)
    g.add_node("plan", plan_node)
    g.add_node("worker", worker_node)
    g.add_node("synthesize", synthesize_node)

    g.add_edge(START, "plan")
    g.add_conditional_edges("plan", fan_out, ["worker"])
    g.add_edge("worker", "synthesize")
    g.add_edge("synthesize", END)
    return g.compile(checkpointer=InMemorySaver())


# ---------------------------------------------------------------------------
# 5. Evaluator-optimizer (generate -> grade -> regenerate)
# ---------------------------------------------------------------------------
class EvalState(TypedDict):
    topic: str
    joke: str
    feedback: str
    score: int
    iterations: int


class Grade(BaseModel):
    score: int = Field(description="Quality score 1-10")
    feedback: str = Field(description="Short feedback on how to improve")


def generate_joke(state: EvalState) -> dict:
    it = state.get("iterations", 0) + 1
    prompt = f"Write a funny joke about {state['topic']}."
    if state.get("feedback"):
        prompt += f"\nPrevious feedback: {state['feedback']}"
    joke = llm.invoke(prompt).content
    if isinstance(joke, list):
        joke = "".join((p.get("text", "") if isinstance(p, dict) else str(p)) for p in joke)
    return {"joke": joke, "iterations": it}


def grade_joke(state: EvalState) -> dict:
    g = llm.with_structured_output(Grade).invoke(f"Rate this joke 1-10 and give feedback:\n{state['joke']}")
    return {"score": g.score, "feedback": g.feedback}


def should_regenerate(state: EvalState) -> str:
    if state.get("score", 0) >= 7 or state.get("iterations", 0) >= 5:
        return "done"
    return "regenerate"


def build_evaluator():
    g = StateGraph(EvalState)
    g.add_node("generate", generate_joke)
    g.add_node("grade", grade_joke)
    
    g.add_edge(START, "generate")
    g.add_edge("generate", "grade")
    g.add_conditional_edges("grade", should_regenerate, {"regenerate": "generate", "done": END})
    return g.compile(checkpointer=InMemorySaver())


# ---------------------------------------------------------------------------
# Registry + smoke test
# ---------------------------------------------------------------------------
PATTERNS = {
    "prompt_chain": build_prompt_chain,
    "parallel": build_parallel,
    "router": build_router,
    "orchestrator": build_orchestrator,
    "evaluator": build_evaluator,
}


def build_all():
    return {name: fn() for name, fn in PATTERNS.items()}


# Default graph for langgraph dev / Studio (parallel pattern).
graph = build_parallel()


if __name__ == "__main__":
    import uuid

    graphs = build_all()
    cfg = {"configurable": {"thread_id": str(uuid.uuid4())}}
    print("parallel ->", graphs["parallel"].invoke({"topic": "cats"}, config=cfg)["combined"][:120])
    cfg2 = {"configurable": {"thread_id": str(uuid.uuid4())}}
    print("router ->", graphs["router"].invoke({"request": "tell me a joke about robots"}, config=cfg2)["output"][:120])
    cfg3 = {"configurable": {"thread_id": str(uuid.uuid4())}}
    print("evaluator ->", graphs["evaluator"].invoke({"topic": "cats"}, config=cfg3)["joke"][:120])

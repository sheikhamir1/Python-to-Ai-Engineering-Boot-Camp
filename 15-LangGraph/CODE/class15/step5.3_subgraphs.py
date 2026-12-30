"""
Phase 5 / Step 5.3: Multi-Agent Orchestration (Subgraphs)

Problem from Step 5.2:
  A single graph can handle one conversation thread, but real-world
  applications need multiple specialized agents working together.
  When you have 40 nodes in one graph, it becomes spaghetti. You
  cannot logically group them or reuse subgraphs across parent graphs.

Solution:
  Compile a complete StateGraph and insert it as a single node inside
  a larger parent graph. The subgraph has its own nodes, edges, and
  state -- it appears as one black-box node to the parent. The parent
  graph routes data between subgraphs.

What problem it solves:
  Code complexity. You group the 5 "Coding" nodes into a Researcher
  subgraph, and the 5 "Writing" nodes into a Writer subgraph. The
  Parent Graph just routes between the two. Each subgraph can be
  developed, tested, and debugged independently.

Key imports:
  - builder.add_node("subgraph_node", subgraph_app.invoke)
      You compile a subgraph into a runnable app, then pass
      its invoke method as a node function to the parent.

  - The subgraph's State flows into and out of the parent's State.
      If they use the same State class, the parent just passes
      state through to the subgraph node and gets it back.

  - No special subgraph syntax required.
      You reuse StateGraph.compile() and pass the result to
      add_node() just like any other function.
"""

import os
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "checkpoints.db")


# ============================================================
# STEP 1: Define State Schema
# ============================================================
class State(BaseModel):
    """Shared State used by both parent and subgraphs.

    Fields:
      - messages: conversation history (passes between subgraphs)
      - action: what action was decided (e.g., 'research', 'write')
      - approved: whether a human has approved
      - result: the final outcome
    """
    messages: Annotated[list, add_messages] = []
    action: str = ""
    approved: bool = False
    result: str = ""


# ============================================================
# STEP 2: Define Subgraph 1 -- "Researcher"
# ============================================================
def research_node(state: State) -> State:
    """Subgraph 1, Node 1: Uses LLM for web research + summarization.

    The LLM reads the conversation history and generates research
    findings about the topic. This demonstrates LLM integration
    within a subgraph.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    print(f"  [research_node] Researching: {state.action}")

    # Build prompts for the LLM
    messages = state.messages if state.messages else [
        HumanMessage(content=f"Research the topic: {state.action}")
    ]
    response = llm.invoke(messages)
    research_text = response.content
    if isinstance(research_text, list):
        research_text = " ".join(
            t.get("text", "") for t in research_text if isinstance(t, dict)
        )
    state.messages.append(AIMessage(content=research_text))
    print(f"  [research_node] Research complete. Findings length: {len(research_text)} chars")
    return state


def build_researcher_subgraph() -> StateGraph:
    """Compile the Researcher subgraph into a runnable app.

    This subgraph has its own nodes and edges. It will be
    inserted as a single node in the parent graph.
    """
    builder = StateGraph(State)
    builder.add_node("research", research_node)

    builder.add_edge(START, "research")
    builder.add_edge("research", END)
    return builder.compile()


# ============================================================
# STEP 3: Define Subgraph 2 -- "Writer"
# ============================================================
def write_node(state: State) -> State:
    """Subgraph 2, Node 1: Uses LLM to draft content based on research.

    The LLM reads the conversation history (including the research
    findings from the previous subgraph) and generates a draft.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    print(f"  [write_node] Writing based on research...")
    if state.messages:
        last_msg = state.messages[-1]
        research_summary = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
    else:
        research_summary = "No research available"

    write_prompt = HumanMessage(content=f"Based on this research, write a brief summary: {research_summary}")
    response = llm.invoke(state.messages + [write_prompt])
    write_text = response.content
    if isinstance(write_text, list):
        write_text = " ".join(
            t.get("text", "") for t in write_text if isinstance(t, dict)
        )
    state.messages.append(AIMessage(content=write_text))
    state.result = write_text
    print(f"  [write_node] Content written. Length: {len(write_text)} chars")
    return state


def build_writer_subgraph() -> StateGraph:
    """Compile the Writer subgraph into a runnable app."""
    builder = StateGraph(State)
    builder.add_node("write", write_node)

    builder.add_edge(START, "write")
    builder.add_edge("write", END)
    return builder.compile()


# ============================================================
# STEP 4: Build the Parent Graph (with subgraphs inserted)
# ============================================================
def decide_action(state: State) -> State:
    """Parent node: sets the action for the agent pipeline."""
    state.action = "analyze market trends Agentic AI"
    print(f"  [decide_action] Parent decided: {state.action}")
    return state


def build_parent_graph(checkpointer) -> StateGraph:
    """Compile the parent graph with subgraphs as nodes.

    Each subgraph is compiled independently, then inserted as a
    node in the parent graph. The parent routes data between them.
    """
    builder = StateGraph(State)

    # Insert the compiled subgraphs as nodes
    builder.add_node("decide_action", decide_action)
    builder.add_node("researcher", build_researcher_subgraph().invoke)
    builder.add_node("writer", build_writer_subgraph().invoke)

    # Define the parent's flow: decide -> research -> write -> done
    builder.add_edge(START, "decide_action")
    builder.add_edge("decide_action", "researcher")
    builder.add_edge("researcher", "writer")
    builder.add_edge("writer", END)

    return builder.compile(checkpointer=checkpointer)


# ============================================================
# STEP 5: Run the Demo
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("DEMONSTRATION: Multi-Agent Orchestration (Subgraphs)")
    print("=" * 60)
    print()

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        checkpointer.setup()
        app = build_parent_graph(checkpointer)

        thread_id = "subgraph_thread_1"
        config = {"configurable": {"thread_id": thread_id}}

        print(">>> Parent graph will call two subgraphs sequentially:")
        print("    1. Researcher subgraph (uses LLM to research topic)")
        print("    2. Writer subgraph (uses LLM to draft based on research)")
        print()

        result = app.invoke(
            {"messages": [HumanMessage(content="Please analyze market trends In Agentic AI")], "action": "", "approved": False, "result": ""},
            config=config,
        )

        print()
        print(">>> Final state:")
        print(f"  Action: {result['action']}")
        print(f"  Result: {result['result']}")
        print()
        print(">>> Message history (shows cross-subgraph flow):")
        for i, msg in enumerate(result["messages"]):
            msg_type = type(msg).__name__
            content = msg.content if hasattr(msg, "content") else str(msg)
            print(f"  [{i}] {msg_type}:")
            print(f"  {content}")
            print()
        print()
        print("Notice: Each subgraph ran as an independent unit.")
        print("The Researcher appended its findings to messages.")
        print("The Writer read those findings and produced content.")
        print("The Parent Graph orchestrated the entire flow.")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

WHAT IS A SUBGRAPH?
===================

  A subgraph is a complete StateGraph that is compiled independently
  and then inserted as a single node in a parent graph. From the
  parent's perspective, the subgraph is a black box: it takes state
  in, does its work, and returns state out.

  Benefits:
    - Code organization: group related nodes into named subgraphs
    - Reusability: a "research" subgraph can be used by multiple
      parent graphs
    - Testability: test subgraphs independently before wiring them
    - Debugging clarity: each subgraph's execution can be traced
      separately

HOW TO INSERT A SUBGRAPH AS A NODE
==================================

  There are two patterns in LangGraph 1.x:

  Pattern A: Pass the compiled app's invoke method:

      researcher_subgraph = build_researcher_subgraph()
      parent.add_node("research", researcher_subgraph.invoke)

  Pattern B: Pass the graph object directly (LangChain's approach):

      researcher_subgraph = build_researcher_subgraph()
      parent.add_node("research", researcher_subgraph)

  Both work. Pattern A is more explicit. Pattern B is more concise
  when the subgraph uses the same State class as the parent.

STATE SHARING BETWEEN PARENT AND SUBGRAPH
=========================================

  The subgraph and parent must use compatible State classes. If they
  are identical (same BaseModel), the parent can pass state directly
  and the subgraph modifies it in place.

  If they differ, you need a wrapper node function that:
    1. Converts the parent's State to the subgraph's input schema
    2. Invokes the subgraph
    3. Converts the subgraph's output back to the parent's State

  Example wrapper:
      def run_researcher(parent_state):
          subgraph_input = {"query": parent_state.action}
          subgraph_output = researcher_subgraph.invoke(subgraph_input)
          parent_state.findings = subgraph_output["summary"]
          return parent_state

SUBGRAPH PERSISTENCE & CHECKPOINTER
===================================

  By default, subgraphs are stateless -- they do NOT inherit the
  parent's checkpointer. Each subgraph invoke is a fresh run with
  no memory across calls.

  To give a subgraph its own persistent memory:
      researcher_subgraph = build_researcher_subgraph()
      researcher_with_cp = researcher_subgraph.compile(
          checkpointer=SqliteSaver.from_conn_string("research.db")
      )
      parent.add_node("research", researcher_with_cp.invoke)

  The subgraph gets its own checkpoints in a separate database.

WHEN TO USE SUBGRAPHS
=====================

  Use subgraphs when:
    - You have 10+ nodes that form a logical group (e.g., all
      "data processing" nodes)
    - You want to reuse a workflow component across multiple parent
      graphs
    - You need to test a complex sub-flow in isolation
    - You want to nest hierarchical agent architectures (parent agent
      delegates to specialist sub-agents)

  Do NOT use subgraphs when:
    - The graph is small (< 10 nodes) -- plain nodes are simpler
    - The subgraphs don't need independent development/testing
    - The flow is strictly linear with no logical grouping
"""
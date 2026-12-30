"""
Phase 3 / Step 3.2: Advanced Tool Execution (Multi-tool, Self-correction, Routing)

Problem from Step 3.1:
  The basic cycle worked, but the LLM only had ONE tool and could only
  answer simple questions in one round-trip.

Upgrade in this step:
  1. Multiple tools (get_weather, get_time, get_joke) -- the LLM picks
     the right one based on the question.
  2. Multi-turn loop -- the LLM can call a tool, see the result, call
     another tool, see that result, and finally synthesize an answer.
  3. A fallback "apologize" node -- if the LLM calls no tool and gives
     an empty answer, the graph routes to a node that apologizes and
     asks the user to rephrase.

What problem it solves:
  Real agents don't know everything upfront. They chain tool calls
  together and know when to give up. This step shows how to wire
  multiple tools, handle the "no tool needed" path, and make the agent
  recover from a dead-end response.
"""

import os
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from pydantic import BaseModel

load_dotenv()


class State(BaseModel):
    messages: Annotated[list, add_messages]


@tool
def get_weather(city: str) -> str:
    """Return the current weather for a city."""
    weather = {
        "paris": "It is sunny and 22C in Paris.",
        "tokyo": "It is rainy and 18C in Tokyo.",
        "new york": "It is snowing and 2C in New York.",
    }
    return weather.get(city.lower(), f"Weather data for {city} is not available.")


@tool
def get_time(city: str) -> str:
    """Return the current time for a city."""
    times = {
        "paris": "14:30 (UTC+1)",
        "tokyo": "22:30 (UTC+9)",
        "new york": "08:30 (UTC-5)",
    }
    return times.get(city.lower(), f"Time data for {city} is not available.")


@tool
def get_joke() -> str:
    """Return a random programming joke."""
    return "Why do programmers prefer dark mode? Because light attracts bugs!"


def llm_node(state: State) -> State:
    """Node 1: The LLM reads history and decides which tool(s) to call.

    With three tools bound, the LLM can choose the right one:
      - get_weather  for weather questions
      - get_time     for time questions
      - get_joke     for joke requests
    The LLM may also make zero tool calls if it thinks it can
    answer directly -- in which case we check for an empty
    response and route to the fallback node.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    llm_with_tools = llm.bind_tools([get_weather, get_time, get_joke])

    response = llm_with_tools.invoke(state.messages)
    state.messages = [response]
    return state


def apologize_node(state: State) -> State:
    """Node 2 (fallback): The LLM gave an empty response -- apologize.

    This handles the edge case where the LLM returns a message with
    no text content and no tool_calls. It produces a graceful fallback.
    """
    apology = AIMessage(content="I apologize, but I cannot answer that question. Could you rephrase it?")
    state.messages = [apology]
    return state


def route_after_llm(state: State) -> str:
    """Routing function: decides next hop after the LLM node.

    Returns:
      "tools"  -- the LLM made a tool call; run ToolNode, then loop back
      "apologize" -- the LLM returned nothing useful; route to fallback
      END         -- the LLM gave a real text answer; finish
    """
    last_message = state.messages[-1]
    if isinstance(last_message, AIMessage):
        if last_message.tool_calls:
            return "tools"
        if not last_message.content:
            return "apologize"
    return "END"


def build_graph() -> StateGraph:
    builder = StateGraph(State)

    builder.add_node("llm", llm_node)
    builder.add_node("tools", ToolNode([get_weather, get_time, get_joke]))
    builder.add_node("apologize", apologize_node)

    builder.add_edge(START, "llm")

    # --- The cycle + fallback ---
    builder.add_conditional_edges(
        source="llm",
        path=route_after_llm,
        path_map={"tools":"tools", "apologize":"apologize", "END":END}
        )
    builder.add_edge("tools", "llm")
    builder.add_edge("apologize", END)

    return builder.compile()


if __name__ == "__main__":
    app = build_graph()

    print("=" * 60)
    print("DEMONSTRATION: Multi-tool LLM + self-correction cycle")
    print("=" * 60)
    print()
    print("Available tools: get_weather(city), get_time(city), get_joke()")
    print()

    test_questions = [
        "What time is it in Tokyo and Paris?",
        "Tell me a joke about programming.",
        "What is the weather in New York?",
        "Can you do quantum physics calculations?",
    ]

    for question in test_questions:
        print("-" * 60)
        print(f"Question: {question}")
        print()

        result = app.invoke({"messages": [HumanMessage(content=question)]})
        msgs = result["messages"] if isinstance(result, dict) else result.messages

        for msg in msgs:
            if msg.type == "human":
                print(f"  [User]   {msg.content}")
            elif msg.type == "tool":
                print(f"  [Tool]   {msg.content}")
            elif msg.type == "ai":
                if msg.tool_calls:
                    for tc in msg.tool_calls:
                        print(f"  [LLM]    Tool call: {tc['name']}({tc['args']})")
                else:
                    text = msg.content
                    if isinstance(text, list):
                        text = " ".join(t.get("text", "") for t in text if isinstance(t, dict))
                    print(f"  [LLM]    {text}")
        print()


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

MULTIPLE TOOLS -- the LLM picks the right one
=============================================

  llm.bind_tools([get_weather, get_time, get_joke])

  All three tools are registered in the LLM's tool schema. The LLM
  reads the user question and selects which tool(s) to invoke:
    - "What time is it in Tokyo?"  -> calls get_time(city="Tokyo")
    - "Tell me a joke"            -> calls get_joke()
    - "What is the weather?"      -> calls get_weather(city="...")

  The LLM can make ZERO tool calls (it thinks it can answer directly)
  or MULTIPLE tool calls in the same message (parallel tool calls).
  ToolNode executes ALL of them and returns ALL results.

MULTI-TURN LOOP -- iterate until done
=====================================

  The cycle is:
    [LLM] -> [tools? yes] -> [ToolNode] -> [LLM sees results] -> ...
    [LLM] -> [no tools]     -> [END]

  Each time the LLM loops back, it sees the ENTIRE conversation:
  the original question, every tool call it made, every tool result
  the ToolNode returned, and every intermediate answer.

  Example multi-turn with get_weather + get_time:
    Turn 1: LLM calls get_weather("Paris") and get_time("Paris") in parallel
    Turn 2: ToolNode returns both results. LLM synthesizes:
            "In Paris it is 14:30 and 22C, sunny."
    Turn 3: LLM has no more tool calls -> routes to END

THE FALLBACK NODE -- handling dead-end LLM responses
====================================================

  route_after_llm checks three conditions:
    1. AIMessage with tool_calls -> "tools" (normal path)
    2. AIMessage with empty content -> "apologize" (LLM gave up)
    3. AIMessage with real content -> END (direct answer)

  Condition 2 handles the edge case where the LLM refuses or returns
  an empty message. Instead of crashing, the graph routes to
  apologize_node which returns a graceful fallback.

  In the demo above, the "quantum physics" question triggers condition 3:
  the LLM gives a long text answer with no tool calls. This correctly
  routes to END.

WHEN TO USE MULTIPLE TOOLS + FALLBACK
=====================================

  Use when:
    - Your agent needs more than one external function
    - You want the LLM to choose the right tool per question
    - You need graceful degradation when the LLM can't answer

  Next step (Step 4.1): Parallel fan-out -- multiple tools execute
  simultaneously for speed.
"""

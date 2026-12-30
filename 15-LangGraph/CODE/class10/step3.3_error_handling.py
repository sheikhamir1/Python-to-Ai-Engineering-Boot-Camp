"""
Phase 3 / Step 3.3: Error Handling & Self-correction in the LLM Cycle

Problem from Step 3.2:
  The advanced graph had multiple tools and a fallback node, but it assumed
  the LLM always makes correct tool calls. In reality, the LLM may:
    - Pass wrong argument types (e.g., city "Mars" not in our dict)
    - Call a tool that raises an exception
    - Generate a tool call with a missing required parameter

Solution:
  When a tool raises an exception, the error is caught and turned into a
  ToolMessage with the error text. This ToolMessage is appended to the
  message history (via add_messages). The LLM loops back (via the
  conditional edge) and sees the error in the conversation. It can then
  correct its mistake and retry.

This is the SELF-CORRECTING agent loop:
  [LLM] -> [ToolNode] -> [error!] -> [ToolMessage with error] -> [LLM retry]

This step uses a custom tool wrapper that intentionally raises errors
under certain conditions, so you can observe the LLM recovering.
"""

import os
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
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
    """Return the current weather for a city.

    Raises:
        ValueError: If the city is not in the known list (simulates
        a real API returning an error for an unknown location).
    """
    weather = {
        "paris": "It is sunny and 22C in Paris.",
        "tokyo": "It is rainy and 18C in Tokyo.",
        "new york": "It is snowing and 2C in New York.",
    }
    result = weather.get(city.lower())
    if result is None:
        raise ValueError(f"Unknown city: '{city}'. Known cities: Paris, Tokyo, New York.")
    return result


@tool
def get_time(city: str) -> str:
    """Return the current time for a city.

    Raises:
        ValueError: If the city is not in the known list.
    """
    times = {
        "paris": "14:30 (UTC+1)",
        "tokyo": "22:30 (UTC+9)",
        "new york": "08:30 (UTC-5)",
    }
    result = times.get(city.lower())
    if result is None:
        raise ValueError(f"Unknown city: '{city}'. Known cities: Paris, Tokyo, New York.")
    return result


def llm_node(state: State) -> State:
    """Node 1: The LLM reads the conversation and decides what to do.

    On the first turn, the LLM might choose a city that does not exist
    (e.g., "Mars"). The ToolNode will return an error in a ToolMessage.
    On the second turn, the LLM sees that error in the history, corrects
    itself, and calls get_weather(city="Paris") instead.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    llm_with_tools = llm.bind_tools([get_weather, get_time])

    response = llm_with_tools.invoke(state.messages)
    state.messages = [response]
    return state


def route_after_llm(state: State) -> str:
    """Routing function: decides next hop after the LLM node.

    Returns:
      "tools"   -- the LLM made a tool call (or retry); run ToolNode
      END       -- the LLM gave a final text answer; finish
    """
    last_message = state.messages[-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return "END"


def handle_tool_error(e: Exception) -> str:
    """Custom error handler: turns tool exceptions into readable strings.

    When a @tool function raises an exception, ToolNode calls this handler.
    The returned string becomes the ToolMessage content, so the LLM sees
    a readable error in the conversation history and can correct itself.
    """
    return f"Tool call failed: {type(e).__name__}: {e}"


def build_graph() -> StateGraph:
    builder = StateGraph(State)

    builder.add_node("llm", llm_node)
    # handle_tool_errors is a callable that converts exceptions into
    # a readable string appended as a ToolMessage -- instead of re-raising
    builder.add_node("tools", ToolNode([get_weather, get_time], handle_tool_errors=handle_tool_error))

    builder.add_edge(START, "llm")

    # The cycle: LLM -> tools -> LLM -> tools -> ... -> END
    builder.add_conditional_edges(
        source="llm",
        path=route_after_llm,
        path_map={"tools":"tools", "END":END}
        )
    builder.add_edge("tools", "llm")

    return builder.compile()


if __name__ == "__main__":
    app = build_graph()

    print("=" * 60)
    print("DEMONSTRATION: ToolNode error handling & LLM self-correction")
    print("=" * 60)
    print()
    print("The LLM is asked: 'What is the weather on Mars?'")
    print("The tool will raise an error for unknown cities.")
    print("The LLM should see the error and correct itself.")
    print()

    result = app.invoke({"messages": [HumanMessage(content="What is the weather on Mars?")]})
    msgs = result["messages"] if isinstance(result, dict) else result.messages

    for msg in msgs:
        if isinstance(msg, HumanMessage):
            print(f"[User]   {msg.content}")
        elif isinstance(msg, ToolMessage):
            label = "[Tool]   (error)" if msg.status != "success" else "[Tool]"
            print(f"{label}   {msg.content}")
        elif isinstance(msg, AIMessage):
            if msg.tool_calls:
                for tc in msg.tool_calls:
                    print(f"[LLM]    Tool call: {tc['name']}({tc['args']})")
            else:
                text = msg.content
                if isinstance(text, list):
                    text = " ".join(t.get("text", "") for t in text if isinstance(t, dict))
                print(f"[LLM]    {text}")
    print()
    print("Notice: The ToolNode executed the LLM's tool call. If the tool")
    print("raised an exception, the error was appended as a ToolMessage.")
    print("The LLM saw the error and corrected its next tool call.")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

HOW ERRORS FLOW IN THE LLM CYCLE
================================

  1. The LLM calls get_weather(city="Mars") in an AIMessage.
  2. ToolNode executes get_weather("Mars"). The function raises ValueError.
  3. ToolNode catches the exception and creates a ToolMessage where:
       - ToolMessage.content  = the error text (e.g., "Unknown city: 'Mars'")
       - ToolMessage.status   = "error" (or similar error indicator)
       - ToolMessage.tool_call_id = matches the original AIMessage's tool_call
  4. This ToolMessage is appended to state['messages'] via add_messages.
  5. The graph loops back to llm_node. The LLM now SEES the error in the
     conversation history: HumanMessage -> AIMessage(tool_call) ->
     ToolMessage(error).
  6. The LLM generates a NEW AIMessage, this time calling get_weather with
     a valid city (e.g., "Paris") based on the error context.

This is why the cycle [LLM] -> [ToolNode] -> [LLM] is called "self-correcting":
  the agent sees its own mistakes and fixes them on the next turn.

WHEN ToolNode DOES NOT CATCH ERRORS
===================================

  If the @tool function has a bug that produces a Python traceback
  (not a clean ValueError), ToolNode still captures it:
    - The traceback is included in the ToolMessage content.
    - The tool_call_id is still set so the LLM can correlate it.
    - The status field marks it as an error.

  In production, you may want to wrap your @tool functions in try/except
  to ensure they always return a clean string (even on failure), so the
  LLM gets a readable error message rather than a raw traceback.

THE add_messages REDUCER AND ERRORS
====================================

  add_messages safely handles ToolMessages with errors:
    - Successful tool results and error results both get appended.
    - Message IDs are still unique per tool call, so there is no
      duplication when the LLM retries the same tool.
    - The LLM sees the full chain: what it asked, what went wrong,
      and can adjust its next call accordingly.

WHEN TO USE THIS PATTERN
=========================

  Use when:
    - Your tools depend on user input that might be invalid
    - Your tools call external APIs that can fail
    - You want the LLM to autonomously recover from failures

  This is the foundation of production agent systems. Phase 5 adds
  RetryPolicy and error_handler for additional resilience beyond
  the LLM's self-correction loop.
"""

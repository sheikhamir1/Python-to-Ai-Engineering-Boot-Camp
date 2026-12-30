"""
Phase 3 / Step 3.1: Basic Tool Execution (LLM + ToolNode cycle)  

Problem from Phase 2:
  The graph had static and dynamic routing, but the LLM was not integrated.
  Nodes were hardcoded functions with no real decision-making power.

Solution:
  Integrate an LLM (Gemini) that can call tools. Bind a Python function
  as a tool using `.bind_tools()`. Use LangGraph's prebuilt `ToolNode`
  to execute the tool. Route a conditional edge back to the LLM.

What problem it solves:
  The LLM becomes an autonomous agent: it reads the conversation, decides
  whether it needs a tool, calls the tool, sees the result, and either
  calls another tool or gives a final answer.

Key imports introduced in this step:

  - from langchain_google_genai import ChatGoogleGenerativeAI
      The LangChain wrapper for Google's Gemini models. Lets you invoke
      the LLM the same way you invoke any LangChain chat model. The model
      name ("gemini-3.5-flash-lite") maps to a real endpoint; check the
      provider's model list if you get a 404.

  - from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
      The three core message types for conversation state:
        HumanMessage  -- what the user sends
        AIMessage     -- what the LLM generates (may contain tool_calls)
        ToolMessage   -- the result returned by the ToolNode after
                         executing an AIMessage's tool_calls

  - from langchain_core.tools import tool
      A decorator that turns a plain Python function into a LangChain
      "tool" object. The decorator automatically generates a JSON schema
      from the function's docstring and type annotations, so the LLM
      knows the function name, parameter names, and types.

  - from langgraph.prebuilt import ToolNode
      LangGraph's prebuilt node for executing tool calls. When the
      graph routes to this node, it reads the AIMessage's tool_calls
      from the history, invokes each corresponding Python function,
      and produces ToolMessage results that get appended to the state.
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
    """Return the current weather for a city."""
    if city.lower() == "paris":
        return "It is sunny and 22C in Paris."
    elif city.lower() == "tokyo":
        return "It is rainy and 18C in Tokyo."
    else:
        return f"Weather data for {city} is not available."

"1 -> Toolcall | Answer ->32C 2. -> History = User Promt + ToolCall + 32C = The Weather is 32C | END"

"1 -> Toolcall(W) | Answer ->32C 2. -> History = User Promt (W) + ToolCall(w) + 32C = The Weather is 32C , ToolCall(T) | Answer -> 5:30pm History = USER prompt + Toocall(T) + weather | "


def llm_node(state: State) -> State:
    """Node 1: The LLM reads history and decides whether to call a tool or answer.

    The LLM is wrapped with `.bind_tools([get_weather])` so it knows the
    get_weather function exists. If the LLM thinks a tool call is needed,
    it returns an AIMessage with `tool_calls` populated. Otherwise it
    returns a plain text answer.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    llm_with_tools = llm.bind_tools([get_weather])

    response = llm_with_tools.invoke(state.messages)
    state.messages = [response]
    return state


def route_after_llm(state: State) -> str:
    """Routing function: decides whether to call a tool or end.

    Returns "tools" if the last message has tool_calls (the LLM wants
    to use a tool). Returns END if the LLM gave a final text answer.
    """
    last_message = state.messages[-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return END


def build_graph() -> StateGraph:
    builder = StateGraph(State)

    builder.add_node("llm", llm_node)
    builder.add_node("tools", ToolNode([get_weather]))

    builder.add_edge(START, "llm")
    builder.add_conditional_edges("llm", route_after_llm)
    builder.add_edge("tools", "llm")

    return builder.compile()


if __name__ == "__main__":
    app = build_graph()

    print("=" * 60)
    print("DEMONSTRATION: LLM + ToolNode cycle (basic)")
    print("=" * 60)
    print()
    print("The LLM is asked: 'What is the weather in Paris?'")
    print()

    result = app.invoke({"messages": [HumanMessage(content="What is the weather in Paris?")]})
    msgs = result["messages"] if isinstance(result, dict) else result.messages

    for msg in msgs:
        if isinstance(msg, HumanMessage):
            print(f"[User]   {msg.content}")
        elif isinstance(msg, ToolMessage):
            print(f"[Tool]   {msg.content}")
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
    print("Notice: The LLM decided to call a tool, the ToolNode executed it,")
    print("and the graph looped back to the LLM, which gave a final answer.")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

THE LLM NODE -- step by step
==============================

  1. ChatGoogleGenerativeAI(model="gemini-3.5-flash")
     Creates the LLM client. The API key is read from GOOGLE_API_KEY
     in the environment (loaded from .env by dotenv).

  2. llm.bind_tools([get_weather])
     Wraps the LLM so the tool schema is injected into every API call.
     The LLM now knows it CAN call get_weather(city: str) -> str.
     The @tool decorator auto-generates the JSON schema from the
     function signature and docstring.

  3. llm_with_tools.invoke(state.messages)
     Sends the full message history to the LLM. Returns an AIMessage
     that EITHER has:
       - tool_calls populated  -> the LLM decided to use a tool
       - content populated     -> the LLM gave a plain text answer

  4. state.messages = [response]
     Overwrites the message list with just the new AIMessage.
     add_messages MERGES this into the history (deduplicating by
     message ID), so the HumanMessage + old AIMessages + new
     AIMessage all remain in the history.

THE TOOLNODE -- what it does under the hood
============================================

  ToolNode is a prebuilt LangGraph node. When the graph routes to it:
    1. It reads the latest AIMessage from state['messages'].
    2. For each entry in AIMessage.tool_calls, it looks up the
       corresponding Python function (e.g., get_weather).
    3. It calls the function with the arguments the LLM specified.
    4. It produces a ToolMessage with the function's return value.
    5. It appends the ToolMessage to the message history (via
       add_messages, so it is safely merged).

THE CONDITIONAL EDGE -- closing the loop
========================================

    builder.add_conditional_edges("llm", route_after_llm)
    builder.add_edge("tools", "llm")

  After llm_node finishes, route_after_llm inspects the last message:
    - If it has tool_calls -> return "tools" -> ToolNode runs ->
      loops back to llm_node (the LLM now sees the tool result).
    - If it has no tool_calls -> return END -> graph terminates
      (the LLM gave a final answer).

  This creates the ITERATIVE loop that defines an agent:
    [LLM] -> [tool needed?] -> yes -> [Tool] -> [LLM sees result] -> ...
                                   -> no  -> [END]

WHY .bind_tools() AND ToolNode ARE SEPARATE
============================================

  - .bind_tools() lives in langchain_core. It tells the LLM what
    functions it can call. It is model-agnostic (works with OpenAI,
    Anthropic, Google, etc.).

  - ToolNode lives in langgraph.prebuilt. It is the execution
    environment that actually CALLS the Python functions.

  You pair a language model with .bind_tools() and pair the same
  tools list with ToolNode. Both must reference the same tool objects
  so the LLM's tool-call names match what ToolNode can resolve.

WHEN TO USE THIS PATTERN
========================

  Use when: your agent needs to call external functions (APIs, DB
  queries, calculations, file lookups) and iterate on the results.

  This is a SINGLE-tool, single-round-trip baseline. Step 3.2 shows
  multiple tools, multi-turn correction, and dynamic routing.
"""

"""
Phase 5 / Step 5.4: Long-Term Memory (Stores + Checkpointer + LLM)

Problem from Step 5.3:
  Subgraphs help organize complex graphs, but the State is still
  scoped to a single thread_id (one conversation). You cannot share
  user preferences, facts, or cache results across different threads
  or conversations. If a user sets their favorite color in one session,
  it is lost in the next.

Solution:
  Use a Store -- a key-value persistence layer independent of any
  single graph run. Stores persist data across threads and
  conversations. You read/write to stores from inside any node, and
  the data persists until you overwrite or delete it.

  Additionally, we use:
  - SqliteSaver (checkpointer): persists per-thread conversation history
  - LLM: generates personalized, natural-language responses based on
    retrieved store data

What problem it solves:
  User preferences: {"user_123": {"favorite_color": "blue"}}
  Shared facts:     {"company": {"address": "123 Main St"}}
  Cache of results: {"weather_cache": {"paris": {...}}}

  These need to persist ACROSS threads and conversations, not just
  within one thread's checkpoint history.

Key imports:
  - from langchain_core.stores import InMemoryStore
      An in-memory store. Fast, simple, survives within a process.
      Data is lost when the process exits. Good for development.

  - store.mset([(namespace_key, {"value": data})])
  - item = store.mget([namespace_key])

  - from langgraph.checkpoint.sqlite import SqliteSaver
      Persists thread checkpoints to SQLite. Survives process restarts.
      Enables time travel (resume, replay) per thread.

  - from langchain_google_genai import ChatGoogleGenerativeAI
      LLM for generating personalized natural-language responses.

  Note: The LangGraph-native Store API (put/get/search) is available
  in newer versions (LangGraph 1.4+). In LangGraph 1.2.12, we use
  the langchain_core.stores API: mset, mget, mdelete.
"""

import os
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.stores import InMemoryStore
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "checkpoints4.db")


# ============================================================
# STEP 1: Define State Schema
# ============================================================
class State(BaseModel):
    """State for a user preference management flow.

    Fields:
      - user_id: identifies which user we are working with
      - action: what the user wants to do ('get_preference' or 'set_preference')
      - preference_value: the value to set or the value retrieved
      - messages: conversation history for LLM interaction
      - result: the final outcome message
    """
    user_id: str = ""
    action: str = ""
    preference_value: str = ""
    messages: Annotated[list, add_messages] = []
    result: str = ""


# ============================================================
# STEP 2: Define the Store
# ============================================================
# InMemoryStore persists data across graph runs within the same process.
# In production, use a Postgres-backed store for multi-process persistence.
store = InMemoryStore()


# ============================================================
# STEP 3: Define Nodes
# ============================================================
def get_preference_node(state: State, config) -> State:
    """Node: reads a user's preference from the Store, then uses LLM
    to generate a personalized natural-language response.

    The `config` parameter provides access to the store via
    config['store'] when compiled with store=store. We also
    use the module-level store as a fallback.
    """
    st = config.get("store", store) if config else store
    namespace_key = ("user_preferences", state.user_id, "favorite_color")
    items = st.mget([namespace_key])
    item = items[0] if items else None

    if item is not None:
        color = item.get("favorite_color", "")
        state.preference_value = color
        # Use LLM to generate a personalized response
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=os.environ["GOOGLE_API_KEY"],
        )
        prompt = HumanMessage(content=f"Hello {state.user_id}! I can see your favorite color is {color}. Tell me why that color is special to you.")
        response = llm.invoke([prompt])
        llm_response = response.content
        if isinstance(llm_response, list):
            llm_response = " ".join(
                t.get("text", "") for t in llm_response if isinstance(t, dict)
            )
        state.messages.append(AIMessage(content=llm_response))
        state.result = f"User '{state.user_id}' favorite color is: {color}"
    else:
        state.result = f"No preference found for user '{state.user_id}'"
    print(f"  [get_preference] {state.result}")
    if state.messages:
        print(f"  [get_preference] LLM says: {state.messages[-1].content}")
    return state


def set_preference_node(state: State, config) -> State:
    """Node: uses LLM to process the user's request, then writes the
    preference to the Store.

    The value persists ACROSS threads and conversations.
    """
    st = config.get("store", store) if config else store

    # Use LLM to confirm the preference being set
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    prompt = HumanMessage(content=f"User {state.user_id} wants to set their favorite color to {state.preference_value}. Confirm this and explain why choosing a favorite color can reflect personality.")
    response = llm.invoke([prompt])
    llm_response = response.content
    if isinstance(llm_response, list):
        llm_response = " ".join(
            t.get("text", "") for t in llm_response if isinstance(t, dict)
        )
    state.messages.append(AIMessage(content=llm_response))

    namespace_key = ("user_preferences", state.user_id, "favorite_color")
    st.mset([(namespace_key, {"favorite_color": state.preference_value})])
    state.result = f"Saved preference for '{state.user_id}': favorite_color={state.preference_value}"
    print(f"  [set_preference] {state.result}")
    print(f"  [set_preference] LLM note: {llm_response}")
    return state


# ============================================================
# STEP 4: Build the Graph
# ============================================================
def route_by_action(state: State) -> str:
    """Router: routes to get or set node based on the action field."""
    if state.action == "get":
        return "get_preference"
    return "set_preference"


def build_graph(checkpointer=None) -> StateGraph:
    """Compile the graph with a Store for long-term memory and a
    checkpointer for per-thread persistence.

    The store is passed at compile time, NOT at invoke time.
    Once compiled, every node can access the store via config.

    The checkpointer persists each thread's state to SQLite,
    enabling resume and time-travel across process restarts.
    """
    builder = StateGraph(State)
    builder.add_node("get_preference", get_preference_node)
    builder.add_node("set_preference", set_preference_node)

    # Route based on action: "get" -> get_preference, else -> set_preference
    builder.add_conditional_edges(
        source=START,
        path=route_by_action,
        path_map={"get_preference": "get_preference", "set_preference": "set_preference"},
    )
    builder.add_edge("get_preference", END)
    builder.add_edge("set_preference", END)

    if checkpointer:
        return builder.compile(store=store, checkpointer=checkpointer)
    return builder.compile(store=store)


# ============================================================
# STEP 5: Run the Demo
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("DEMONSTRATION: Long-Term Memory (Stores + Checkpointer + LLM)")
    print("=" * 60)
    print()

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        checkpointer.setup()
        app = build_graph(checkpointer)

        # --- Thread 1: User sets their favorite color ---
        print(">>> Thread 1: User 'alice' sets favorite color to 'blue'")
        result1 = app.invoke(
            {
                "user_id": "alice",
                "action": "set",
                "preference_value": "blue",
                "messages": [HumanMessage(content="Hi, I'm alice. I want to set my favorite color.")],
                "result": "",
            },
            config={"configurable": {"thread_id": "thread_1"}},
        )
        print(f"  Result: {result1['result']}")
        print()

        # --- Thread 2: Different thread reads alice's preference ---
        print(">>> Thread 2: New conversation (different thread), reads alice's preference")
        result2 = app.invoke(
            {
                "user_id": "alice",
                "action": "get",
                "preference_value": "",
                "messages": [HumanMessage(content="What is my favorite color?")],
                "result": "",
            },
            config={"configurable": {"thread_id": "thread_2"}},
        )
        print(f"  Result: {result2['result']}")
        print()

        # --- Thread 3: alice updates her color ---
        print(">>> Thread 3: User 'alice' updates favorite color to 'green'")
        result3 = app.invoke(
            {
                "user_id": "alice",
                "action": "set",
                "preference_value": "green",
                "messages": [HumanMessage(content="Actually, I want to change my favorite color.")],
                "result": "",
            },
            config={"configurable": {"thread_id": "thread_3"}},
        )
        print(f"  Result: {result3['result']}")
        print()

        # --- Thread 4: alice reads her updated preference ---
        print(">>> Thread 4: User 'alice' reads her (updated) preference")
        result4 = app.invoke(
            {
                "user_id": "alice",
                "action": "get",
                "preference_value": "",
                "messages": [HumanMessage(content="What is my favorite color now?")],
                "result": "",
            },
            config={"configurable": {"thread_id": "thread_4"}},
        )
        print(f"  Result: {result4['result']}")
        print()

        # --- Thread 5: different user, empty preference ---
        print(">>> Thread 5: User 'charlie' checks his own preference (never set)")
        result5 = app.invoke(
            {
                "user_id": "charlie",
                "action": "get",
                "preference_value": "",
                "messages": [HumanMessage(content="Do I have a favorite color set?")],
                "result": "",
            },
            config={"configurable": {"thread_id": "thread_5"}},
        )
        print(f"  Result: {result5['result']}")
        print()

        # --- Resume Thread 2: show checkpointer memory ---
        print(">>> Resume Thread 2: Same thread_id 'thread_2', continuing conversation")
        result6 = app.invoke(
            {
                "user_id": "alice",
                "action": "get",
                "preference_value": "",
                "messages": [HumanMessage(content="What was my previous favorite color?")],
                "result": "",
            },
            config={"configurable": {"thread_id": "thread_2"}},
        )
        print(f"  Result: {result6['result']}")
        print()

        print(">>> Key observation:")
        print("  Threads 1-5 use DIFFERENT thread_ids with a SQLite checkpointer.")
        print("  Each thread's conversation history is persisted to checkpoints4.db.")
        print("  You can resume any thread_id to continue the conversation.")
        print()
        print("  The Store (InMemoryStore) persists 'alice' -> {'favorite_color': 'green'}")
        print("  across ALL threads. Thread 2 and Thread 4 can read alice's")
        print("  preference even though they are separate conversations.")
        print()
        print("  WITH a checkpointer alone, alice's preference would only exist")
        print("  in alice's thread. The Store enables cross-thread persistence.")
        print()
        print("  WITH a store alone, conversation history would be lost when")
        print("  the process restarts. The checkpointer preserves state per thread.")
        print()
        print("  Using BOTH: checkpointer for conversation memory + store for")
        print("  global shared data. The LLM generates personalized responses")
        print("  based on the retrieved preferences.")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

WHAT IS A STORE?
================

  A Store is a key-value persistence layer for LangGraph that is
  independent of any single graph run. Unlike checkpointers (which
  scope state to a thread_id), stores provide:

  - Cross-thread persistence: data shared across all conversations
  - Independent namespace: organized by namespace/key tuples
  - Long-term retention: data persists until explicitly deleted

  Stores complement checkpointers:
    - Checkpointer: short-term, thread-scoped, per-conversation history
    - Store: long-term, global, user preferences and shared facts

STORE API (langchain_core.stores.InMemoryStore)
================================================

  Creating a store:
      from langchain_core.stores import InMemoryStore
      store = InMemoryStore()

  Compiling with a store (LangGraph 1.2.12):
      app = builder.compile(store=store)

  Inside a node (via config parameter):
      def my_node(state, config):
          st = config.get("store", store)

          # Write
          st.mset([(namespace_key, {"key": "value"})])

          # Read
          items = st.mget([namespace_key])
          item = items[0] if items else None

  Note: The LangGraph-native Store API (put/get/search) is available
  in LangGraph 1.4+. In LangGraph 1.2.12, we use the langchain_core.stores
  API: mset, mget, mdelete, yield_keys.

STORE vs CHECKPOINTER -- When to Use Which
==========================================

  Use a Checkpointer when:
    - You need full conversation history (all messages back-and-forth)
    - State is specific to a single user session
    - You need time-travel (replay/fork) for debugging
    - State can be reconstructed from the conversation

  Use a Store when:
    - You need data shared across users/conversations
    - You need persistent user preferences
    - You want a cache layer that outlives individual sessions
    - You need to look up entities by ID across threads

  You can use BOTH in the same graph:
      app = builder.compile(
          checkpointer=sqlite_saver,
          store=in_memory_store
      )

  This gives you:
    - Per-thread conversation memory (checkpointer)
    - Global persistent data (store)

WHEN TO USE STORES
==================

  Use stores when:
    - You need cross-conversation persistence (user prefs, facts)
    - Multiple users/agents need to share data
    - You want a cache layer that outlives individual sessions
    - You need to look up entities by ID across threads

  Do NOT use stores when:
    - All you need is conversation history (use a checkpointer)
    - Data is strictly per-thread (checkpointers are simpler)
    - You need to query historical states (use get_state_history)

NEXT STEPS
==========

  Step 5.5: Time Travel (Replay & Fork from checkpoints)
  Step 5.6: Resilience (Retry, Error Handling, Idempotency)
  Step 6.1: Retry Policies & Error Handlers (advanced)
  Step 6.2: Execution Introspection (runtime)
"""
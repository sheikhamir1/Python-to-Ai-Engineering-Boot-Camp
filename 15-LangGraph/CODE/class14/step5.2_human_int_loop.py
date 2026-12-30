"""
Phase 5 / Step 5.2: Human-in-the-Loop (interrupt)

Problem from Step 5.1:
  Checkpointers give the graph persistence, but the graph is still fully
  autonomous. There is no way to pause execution, ask a human for approval,
  and then resume. An agent might send an email or delete a record without
  human oversight.

Solution:
  Use the `interrupt()` primitive inside a node. When the graph reaches
  an interrupt() call, it freezes the current thread on the checkpointer.
  Execution halts. The thread stays frozen until you call `app.invoke()`
  again with the SAME thread_id and pass a `Command(resume=<value>)`
  as the first argument to invoke(). The resume value becomes the
  return value of interrupt() inside the node, allowing the node to
  branch on the human's decision.

Key imports:
  - from langgraph.types import interrupt, Command
      interrupt() -- pauses the graph and returns a value when resumed
      Command(resume=True) -- passed as the first arg to invoke() to
      unblock the graph

  - interrupt() REQUIRES a checkpointer (from Step 5.1) to work.
      The frozen state is persisted to the checkpointer's backing store.
      Without a checkpointer, interrupt() raises an error.

  - SqliteSaver.from_conn_string(DB_PATH)
      Context manager that creates/opens the SQLite database.
      Call .setup() to ensure tables exist.
"""

import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from pydantic import BaseModel

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "checkpoints.db")


# ============================================================
# STEP 1: Define State Schema
# ============================================================
class State(BaseModel):
    """State for a 'delete user' approval flow.

    Fields:
      - messages: conversation history (used by LLM decision node)
      - action: what the agent decided to do (e.g., 'delete_user')
      - approved: whether a human has approved the action
      - result: the final outcome message after execution
    """
    messages: list = []
    action: str = ""
    approved: bool = False
    result: str = ""


# ============================================================
# STEP 2: Define Nodes
# ============================================================
def decide_action(state: State) -> State:
    """Node: decides what action to take (simulating LLM/agent decision).

    In a real agent, the LLM would decide to delete a user based on
    a conversation. Here we hardcode it to demonstrate the interrupt.
    """
    state.action = "delete_user"
    print(f"  [decide_action] Agent decided to: {state.action}")
    return state


def decide_action_llm(state: State) -> State:
    """Node: uses the LLM to decide what action to take.

    The LLM reads a conversation and decides whether to delete a user.
    The model returns either 'delete_user' or 'no_action' as its response.
    If the LLM decides to delete, the graph will hit the interrupt().
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    messages = state.messages or [HumanMessage(content=state.action)]
    response = llm.invoke(messages)
    text = response.content
    if isinstance(text, list):
        text = " ".join(t.get("text", "") for t in text if isinstance(t, dict))
    text = text.strip().lower()
    if "delete" in text or "yes" in text:
        state.action = "delete_user"
    else:
        state.action = "no_action"
    print(f"  [decide_action_llm] Agent decided to: {state.action}")
    return state


def request_human_approval(state: State) -> State:
    """Node: blocks on interrupt() until a human approves.

    The interrupt() call freezes the graph. The message passed to
    interrupt() is shown to the human (in a UI or CLI) so they know
    what they are approving.

    When resumed with Command(resume=True/False), the return value
    of interrupt() is what was passed as `resume` in the Command.
    """
    print(f"  [request_human_approval] Pausing for human review...")
    human_decision = interrupt(
        f"Agent wants to delete user. Approve this action? "
        f"Action: {state.action}"
    )
    state.approved = human_decision
    print(f"  [request_human_approval] Human approved: {state.approved}")
    return state


def execute_action(state: State) -> State:
    """Node: executes the action only if human approved."""
    if state.approved:
        state.result = f"SUCCESS: User deleted via action '{state.action}'"
    else:
        state.result = "BLOCKED: Human denied the delete request."
    print(f"  [execute_action] {state.result}")
    return state


# ============================================================
# STEP 3: Build the Graph
# ============================================================
def route_based_on_action(state: State):
    """Routing function: if LLM decided to delete, go to interrupt.
    Otherwise skip straight to no-action node."""
    if state.action == "delete_user":
        return "request_approval"
    else:
        return "no_action"


def no_action_node(state: State) -> State:
    """Node: handles the case where the agent decided NOT to delete."""
    state.result = "INFO: No destructive action needed. Continuing."
    print(f"  [no_action] {state.result}")
    return state


def build_graph(checkpointer, use_llm: bool = False) -> StateGraph:
    """Compile the graph with a checkpointer (required for interrupt).

    The checkpointer persists the frozen state while the graph
    waits for the human's response.

    Args:
        checkpointer: the SqliteSaver or PostgresSaver instance
        use_llm: if True, uses decide_action_llm (calls Gemini API).
                 if False, uses decide_action (hardcoded).
    """
    builder = StateGraph(State)
    if use_llm:
        builder.add_node("decide_action", decide_action_llm)
    else:
        builder.add_node("decide_action", decide_action)
    builder.add_node("request_approval", request_human_approval)
    builder.add_node("execute_action", execute_action)
    builder.add_node("no_action", no_action_node)

    builder.add_edge(START, "decide_action")

    # Route based on whether action is delete or not
    builder.add_conditional_edges(
        "decide_action", route_based_on_action,
        {"request_approval": "request_approval", "no_action": "no_action"}
    )

    builder.add_edge("request_approval", "execute_action")
    builder.add_edge("execute_action", END)
    builder.add_edge("no_action", END)
    return builder.compile(checkpointer=checkpointer)


# ============================================================
# STEP 4: Run the Demo (Interrupt + Resume)
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("DEMONSTRATION: Human-in-the-Loop with interrupt()")
    print("=" * 60)
    print()

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        checkpointer.setup()
        # Demo 1: hardcoded decision
        app = build_graph(checkpointer, use_llm=False)
        # Demo 2: LLM-driven decision
        app_llm = build_graph(checkpointer, use_llm=True)

        # ===== DEMO 1: Hardcoded decision (no LLM) =====
        print(">>> DEMO 1: Hardcoded 'delete_user' decision")
        print()
        thread_id = "delete_thread_1"
        config = {"configurable": {"thread_id": thread_id}}

        print(">>> Phase 1: Agent decides, then graph PAUSES at interrupt")
        result1 = app.invoke(
            {"messages": [], "action": "", "approved": False, "result": ""},
            config=config,
        )

        print()
        print(">>> Graph is now FROZEN. State saved to checkpoint.")
        state_dict = result1
        print(f"  Current state: action={state_dict.get('action')}, approved={state_dict.get('approved')}")
        print()

        print(">>> Phase 2: Human approves -- resuming with Command(resume=True)")
        result2 = app.invoke(
            Command(resume=True),
            config=config,
        )
        print(f"  Final result: {result2['result']}")
        print()

        print(">>> Phase 3: New thread -- Human DENIES the action")
        thread_id2 = "delete_thread_2"
        config2 = {"configurable": {"thread_id": thread_id2}}

        app.invoke(
            {"messages": [], "action": "", "approved": False, "result": ""},
            config=config2,
        )
        print("  Graph paused again for thread 'delete_thread_2'")

        result3 = app.invoke(
            Command(resume=False),
            config=config2,
        )
        print(f"  Final result: {result3['result']}")
        print()
        print("Notice: both threads hit interrupt(). Thread 1 was APPROVED,")
        print("thread 2 was DENIED. The interrupt() + Command(resume=) pattern")
        print("gives you full human control over sensitive operations.")
        print()

        # ===== DEMO 2: LLM-driven decision =====
        print("-" * 60)
        print(">>> DEMO 2: LLM-driven decision (uses Gemini API)")
        print()

        thread_id3 = "llm_thread_1"
        config3 = {"configurable": {"thread_id": thread_id3}}

        print(">>> Phase 1: LLM decides whether to delete or not")
        result4 = app_llm.invoke(
            {
                "messages": [HumanMessage(content="The user 'admin' ran an unauthorized delete query on the production database. Should we terminate their account?")],
                "action": "",
                "approved": False,
                "result": "",
            },
            config=config3,
        )
        action_taken = result4.get("action", "")
        if result4.get("__interrupt__"):
            print(f"  LLM decided: {action_taken} -> Graph PAUSED at interrupt")
            print(">>> Human approves -- resuming...")
            result5 = app_llm.invoke(Command(resume=True), config=config3)
            print(f"  Final result: {result5['result']}")
        else:
            print(f"  LLM decided: {action_taken} -> No interrupt triggered (safe path)")
            print(f"  Final result: {result4['result']}")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

WHAT IS interrupt()?
====================

  interrupt() is a control-flow primitive that PAUSES graph execution.
  When a node calls:

      human_answer = interrupt("Approve this action?")

  The graph stops. The message ("Approve this action?") is surfaced
  to the human (via UI, CLI, or API response). The node's execution
  is suspended at that exact line.

  The thread's state is frozen on the checkpointer. No further nodes
  run until the graph is resumed.

  To resume, the caller invokes again with the SAME thread_id
  and passes a Command object as the FIRST argument to invoke():

      app.invoke(
          Command(resume=True),
          config={"configurable": {"thread_id": "user_123"}}
      )

  The value passed as `resume` (True/False, or any value) becomes
  the return value of interrupt() inside the node. Execution
  continues from where it paused.

IMPORTANT: interrupt() REQUIRES a checkpointer
================================================

  interrupt() only works when the graph was compiled with a
  checkpointer (SqliteSaver, PostgresSaver, etc.). The frozen
  state is persisted to the checkpointer's backing store.

  Without a checkpointer:
      RuntimeError: interrupt() requires a checkpointer

  This is by design: the frozen state must survive process
  restarts so that a human can approve later, possibly from
  a different machine or session.

THE Command OBJECT
==================

  Command is passed as the FIRST argument to invoke() to resume
  an interrupted graph. It has these key parameters:

  - resume (any): the value that interrupt() returns
  - goto (str, optional): redirect to a different node
  - update (dict, optional): update state before resuming

  Example:
      # Approve the action, continue normal flow
      app.invoke(Command(resume=True), config=config)

      # Deny the action, skip to end
      app.invoke(Command(resume=False, goto="handle_denial"), config=config)

WHY PASS Command as THE FIRST ARG TO invoke()
=============================================

  In LangGraph 1.x, the Command object is passed as the `input`
  argument to invoke(), NOT as a separate `command=` kwarg. This
  is because invoke() accepts either:
    - A dict (normal state input)
    - A Command (resume signal)
    - None (resume with no state update)

  The checkpointer + thread_id identify WHICH frozen thread to resume.
  The Command tells it HOW to resume.

WHEN TO USE interrupt()
=======================

  Use interrupt() when:
    - A sensitive action needs human approval (delete, publish, send)
    - You want to ask a human for clarification mid-conversation
    - You need to collect a human-provided input (e.g., a rating)
    - The agent should pause before spending money or calling APIs

  Do NOT use interrupt() when:
    - The task is fully autonomous and no human oversight is needed
    - You only need persistence (use a checkpointer alone for that)
    - Performance is critical (interrupts add a checkpoint round-trip)

HUMAN-IN-THE-LOOP ARCHITECTURE
==============================

  The typical pattern in production (e.g., FastAPI + React frontend):

  1. POST /chat  {"message": "Delete user 123"}
     -> Agent runs, hits interrupt(), returns:
        {"__interrupt__": [{"value": "Approve delete?"}]}

  2. User clicks "Approve" in the UI.

  3. POST /chat  {"command": {"resume": true}, "thread_id": "user_123"}
     -> Graph resumes, agent completes the action, returns:
        {"result": "User deleted successfully"}

  The thread_id ties the two calls together, and the checkpointer
  keeps the frozen state safe between them.

NEXT STEPS
==========

  Step 5.3: Multi-agent orchestration with subgraphs
  Step 5.4: Long-term memory with stores
  Step 5.5: Time travel (replay and fork from checkpoints)
"""
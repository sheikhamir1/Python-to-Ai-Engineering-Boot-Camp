"""
Phase 6 / Step 6.1: Retry Policies & Error Handlers (Advanced + LLM)

Problem from Step 5:
  RetryPolicy and error_handler were demonstrated, but only with
  a simple "always retry then fallback" pattern. Real production
  systems need more sophisticated handling:

  - Different backoff strategies (exponential, constant, linear)
  - Inspecting the error type to route to DIFFERENT recovery nodes
  - Using the runtime config to access retry context
  - Combining retry policies with interrupts for human escalation

  Additionally, we integrate an LLM so that:
  - The payment confirmation is generated naturally by the LLM
  - Error explanations are human-readable (not raw exception text)
  - Recovery suggestions are contextually relevant
  - Refund/confirmation messages are personalized

What problem it solves:
  Network flakiness, rate limits, and API failures are inevitable.
  Without resilience, a single failure kills the entire graph.
  With advanced retry policies, error handlers, and LLM-powered
  explanations, the graph recovers gracefully AND communicates
  clearly to the user.

Key imports:
  - from langgraph.types import RetryPolicy, Command, interrupt
  - from langgraph.errors import NodeError

  - from langchain_google_genai import ChatGoogleGenerativeAI
      LLM used for payment confirmations, error explanations,
      recovery suggestions, and final summaries.

  - RetryPolicy(max_attempts=N, backoff="exponential", initial_interval=...)
  - error_handler: (state, config, error: NodeError) -> Command

Key patterns:
  - Exponential backoff with jitter prevents thundering herd
  - Inspect error.type to route to specific recovery handlers
  - Use config['configurable']['retry_count'] for context-aware recovery
  - Combine retry exhaustion with interrupt() for human escalation
  - LLM generates human-readable error explanations and recovery paths
"""

import os
import random
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.errors import NodeError
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.types import RetryPolicy, Command, interrupt
from langgraph.checkpoint.sqlite import SqliteSaver
from pydantic import BaseModel

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "checkpoints6_1.db")


# ============================================================
# STEP 1: Define State Schema
# ============================================================
class State(BaseModel):
    """State for an advanced error handling payment pipeline.

    Fields:
      - task: the task description (payment amount as string)
      - result: the final result or error message
      - error_type: categorizes what kind of error occurred
      - retry_count: how many times the main node was retried
      - human_escalated: whether the error was escalated to a human
      - messages: conversation history for LLM interaction
      - analysis: LLM-generated analysis of the error or result
    """
    task: str = ""
    result: str = ""
    error_type: str = ""
    retry_count: int = 0
    human_escalated: bool = False
    messages: Annotated[list, add_messages] = []
    analysis: str = ""


# ============================================================
# STEP 2: Define a Flaky Node with Different Error Types + LLM
# ============================================================
class RateLimitError(Exception):
    """Rate limit error - retryable with backoff."""
    pass


class DataNotFoundError(Exception):
    """Data not found error - not retryable, needs different handling."""
    pass


def process_payment(state: State) -> State:
    """Node: processes a payment, with different failure modes.

    Simulates three outcomes:
      1. Success (20% chance) - LLM generates payment confirmation
      2. Rate limit error (50% chance) - retryable
      3. Data not found (30% chance) - not retryable (goes to error handler)

    The retry policy will retry rate limit errors but
    not data-not-found errors (error_handler handles those).
    """
    state.retry_count += 1
    roll = random.random()

    if roll < 0.2:
        # Success: use LLM to generate a payment confirmation
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=os.environ["GOOGLE_API_KEY"],
        )
        response = llm.invoke([HumanMessage(content=f"Confirm this payment of ${state.task} was successfully processed. Mention that the transaction is complete and funds will be available within 1-2 business days. Keep it concise.")])
        llm_text = response.content
        if isinstance(llm_text, list):
            llm_text = " ".join(
                t.get("text", "") for t in llm_text if isinstance(t, dict)
            )
        state.result = llm_text
        state.messages.append(AIMessage(content=llm_text))
        print(f"  [process_payment] SUCCESS on attempt {state.retry_count}")
        print(f"  [process_payment] LLM confirmation: {llm_text}")
        return state

    elif roll < 0.7:
        # Rate limit - retryable
        print(f"  [process_payment] Rate limit hit on attempt {state.retry_count}")
        raise RateLimitError(f"API rate limit exceeded (attempt {state.retry_count})")

    else:
        # Data not found - NOT retryable
        print(f"  [process_payment] Data not found on attempt {state.retry_count}")
        raise DataNotFoundError(f"Transaction record not found (attempt {state.retry_count})")


# ============================================================
# STEP 3: Error Handlers with Routing Logic + LLM
# ============================================================
def error_handler_payment(state: State, config, error: NodeError) -> Command:
    """Advanced error handler: routes based on error type.

    Uses an LLM to generate a human-readable explanation of the error
    and the chosen recovery strategy.

    - RateLimitError: escalate to human for review
    - DataNotFoundError: route to a data recovery node
    - Other errors: route to general failure handler
    """
    error_msg = str(error.error)
    print(f"  [error_handler] Error after {state.retry_count} attempts: {error_msg}")

    # Use LLM to humanize the error explanation
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    explanation_prompt = HumanMessage(content=f"Explain this payment processing error in one clear sentence for a user: '{error_msg}'. Keep it simple and reassuring.")
    response = llm.invoke([explanation_prompt])
    llm_explanation = response.content
    if isinstance(llm_explanation, list):
        llm_explanation = " ".join(
            t.get("text", "") for t in llm_explanation if isinstance(t, dict)
        )
    state.analysis = llm_explanation
    state.messages.append(AIMessage(content=llm_explanation))
    print(f"  [error_handler] LLM explanation: {llm_explanation}")

    if "rate limit" in error_msg.lower():
        # Escalate to human - rate limits may need manual intervention
        state.error_type = "rate_limit"
        state.human_escalated = True
        # Use interrupt to pause for human decision
        human_decision = interrupt(
            f"Payment processing hit a rate limit after {state.retry_count} attempts. "
            f"Error: {error_msg}. Should we retry with a longer delay?"
        )
        if human_decision:
            return Command(goto="process_payment", update={"retry_count": 0})
        else:
            return Command(goto="refund_failed", update={
                "error_type": "rate_limit_escalated",
                "result": f"Payment of ${state.task} failed due to rate limit. Escalated to human for manual review.",
            })

    elif "not found" in error_msg.lower():
        # Data not found - try data recovery
        return Command(goto="data_recovery", update={
            "error_type": "data_not_found"
        })

    else:
        # Unknown error - general failure
        return Command(goto="refund_failed", update={
            "error_type": "unknown",
            "result": f"Payment failed: {error_msg}",
        })


def data_recovery_node(state: State) -> State:
    """Node: attempts to recover missing transaction data.

    Uses LLM to generate contextual recovery suggestions.
    """
    print(f"  [data_recovery] Attempting data recovery...")

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    response = llm.invoke([HumanMessage(content=f"Suggest a recovery action for a payment of ${state.task} where the transaction record was not found. Provide one concise recovery step.")])
    llm_text = response.content
    if isinstance(llm_text, list):
        llm_text = " ".join(
            t.get("text", "") for t in llm_text if isinstance(t, dict)
        )
    state.analysis = llm_text
    state.messages.append(AIMessage(content=llm_text))

    state.result = f"Data recovered for transaction ${state.task}. {llm_text}"
    state.error_type = "recovered"
    print(f"  [data_recovery] Recovery plan: {llm_text}")
    return state


def refund_failed_node(state: State) -> State:
    """Node: handles failed payments by issuing a refund.

    Uses LLM to generate a clear, customer-friendly refund message.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    response = llm.invoke([HumanMessage(content=f"Generate a customer-friendly message explaining that a payment of ${state.task} has been refunded due to this error: '{state.error_type}'. Keep it polite and reassuring.")])
    llm_text = response.content
    if isinstance(llm_text, list):
        llm_text = " ".join(
            t.get("text", "") for t in llm_text if isinstance(t, dict)
        )
    state.analysis = llm_text
    state.messages.append(AIMessage(content=llm_text))

    state.result = llm_text
    print(f"  [refund_failed] {llm_text}")
    return state


def payment_complete_node(state: State) -> State:
    """Node: marks payment as complete.

    Uses LLM to generate a summary if the result is not already set.
    """
    if not state.result:
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=os.environ["GOOGLE_API_KEY"],
        )
        response = llm.invoke([HumanMessage(content=f"Summarize that a payment of ${state.task} has been completed successfully. One sentence.")])
        state.result = response.content
    print(f"  [payment_complete] {state.result}")
    return state


# ============================================================
# STEP 4: Build the Graph with Advanced Retry Policy
# ============================================================
def build_graph(checkpointer=None) -> StateGraph:
    """Compile the graph with advanced retry and error handling.

    RetryPolicy with:
      - max_attempts=3: try 3 times before giving up
      - initial_interval=0.5: start with 0.5s delay
      - max_interval=3.0: cap delay at 3 seconds
      - jitter=True: add randomness to prevent thundering herd

    Error handler routes to different recovery nodes based on
    error type, and can trigger interrupt() for human review.
    LLM generates human-readable explanations throughout.
    """
    builder = StateGraph(State)

    # Main payment node with retry policy
    builder.add_node(
        "process_payment",
        process_payment,
        retry_policy=RetryPolicy(
            max_attempts=3,
            initial_interval=0.5,
            max_interval=3.0,
            jitter=True,
        ),
        error_handler=error_handler_payment,
    )

    # Recovery nodes
    builder.add_node("data_recovery", data_recovery_node)
    builder.add_node("refund_failed", refund_failed_node)
    builder.add_node("payment_complete", payment_complete_node)

    # Wire up the flow
    builder.add_edge(START, "process_payment")
    builder.add_edge("process_payment", "payment_complete")
    # Error handler routes here
    builder.add_edge("data_recovery", "process_payment")  # Retry after recovery
    builder.add_edge("refund_failed", END)
    builder.add_edge("payment_complete", END)

    if checkpointer:
        return builder.compile(checkpointer=checkpointer)
    return builder.compile()


# ============================================================
# STEP 5: Run the Demo
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("DEMONSTRATION: Advanced Retry Policies & Error Handlers (LLM)")
    print("=" * 60)
    print()

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        checkpointer.setup()
        app = build_graph(checkpointer)

        # Test 1: Rate limit error -> human escalation via interrupt
        print(">>> Test 1: Rate limit error (may trigger interrupt)")
        print()
        random.seed(50)  # Tends to produce rate limit errors

        result1 = app.invoke(
            {"task": "50.00", "result": "", "error_type": "",
             "retry_count": 0, "human_escalated": False,
             "messages": [], "analysis": ""},
            config={"configurable": {"thread_id": "payment_rate_limit"}},
        )

        print(f"\n  Task: ${result1['task']}")
        print(f"  Result: {result1['result']}")
        print(f"  Error type: {result1['error_type']}")
        print(f"  Human escalated: {result1['human_escalated']}")
        print(f"  LLM analysis: {result1['analysis']}")
        print()

        # If the graph was interrupted, demonstrate resuming
        if result1.get("__interrupt__"):
            print(">>> Resuming from interrupt (human chose to retry)...")
            from langgraph.types import Command as Cmd
            result1_resume = app.invoke(
                Cmd(resume=True),
                config={"configurable": {"thread_id": "payment_rate_limit"}},
            )
            print(f"  Result after resume: {result1_resume['result']}")
            print(f"  LLM analysis: {result1_resume['analysis']}")
            print()

        # Test 2: Successful payment (retry eventually succeeds)
        print(">>> Test 2: Payment that eventually succeeds (with LLM confirmation)")
        print()
        random.seed(10)  # Tends to produce successes

        result2 = app.invoke(
            {"task": "25.00", "result": "", "error_type": "",
             "retry_count": 0, "human_escalated": False,
             "messages": [], "analysis": ""},
            config={"configurable": {"thread_id": "payment_success"}},
        )
        print(f"\n  Result: {result2['result']}")
        print(f"  LLM confirmation: {result2['result']}")
        print()

        # Test 3: Data not found -> data recovery -> retry
        print(">>> Test 3: Data not found -> recovery -> retry")
        print()
        random.seed(20)  # Tends to produce data not found

        result3 = app.invoke(
            {"task": "100.00", "result": "", "error_type": "",
             "retry_count": 0, "human_escalated": False,
             "messages": [], "analysis": ""},
            config={"configurable": {"thread_id": "payment_recovery"}},
        )
        print(f"\n  Result: {result3['result']}")
        print(f"  Error type: {result3['error_type']}")
        print(f"  LLM recovery plan: {result3['analysis']}")

    print()
    print(">>> Key observations:")
    print("  1. RetryPolicy with exponential backoff retries rate limit errors")
    print("  2. After retries exhausted, error_handler routes based on error type")
    print("  3. LLM generates human-readable error explanations and recovery plans")
    print("  4. Human escalation via interrupt() when automated recovery fails")
    print("  5. DataNotFoundError triggers data recovery, not a direct retry")
    print("  6. Each error type has a tailored recovery strategy")
    print("  7. Payment confirmations and refund messages are LLM-generated")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

ADVANCED RETRY POLICY PARAMETERS
================================

  RetryPolicy accepts these parameters:

  - max_attempts (int): Total attempts before giving up (default 3)
  - initial_interval (float): Initial delay in seconds (default 0.5)
  - backoff_factor (float): Multiplier for exponential backoff (default 2.0)
  - max_interval (float): Maximum delay cap (default 128.0)
  - jitter (bool): Add randomness to delay (default True)
  - retry_on (type or callable): Which exceptions to retry on

  Exponential backoff formula:
      delay = min(initial_interval * (backoff_factor ** attempt), max_interval) + jitter

  With initial_interval=0.5, backoff_factor=2.0, max_interval=3.0, jitter=True:
      Attempt 1: ~0.5s + jitter
      Attempt 2: ~1.0s + jitter
      Attempt 3: ~2.0s + jitter (capped at max_interval)

WHY JITTER MATTERS
==================

  Without jitter, all workers hitting a rate-limited API will retry
  at the same intervals, creating a "thundering herd" that re-overloads
  the server. Jitter randomizes the delay so retries are spread out.

  This is critical in production with multiple workers/agents.

ERROR HANDLER SIGNATURE
=======================

  def error_handler(state, config, error: NodeError) -> Command

  Parameters:
    - state: current State object
    - config: RunnableConfig (has 'configurable', 'run_info')
    - error: NodeError with .error (the exception) and .node (node name)

  Returns:
    - Command(goto="next_node", update={"field": "value"})

  The update dict is MERGED into the state before routing.

  LLM in error_handler:
    Use an LLM to generate human-readable error explanations that
    can be stored in state.analysis and shown to the user. This makes
    technical errors understandable to non-technical stakeholders.

ERROR TYPE INSPECTION
=====================

  The error_handler inspects error.error (the actual exception):

      error_msg = str(error.error)
      if "rate limit" in error_msg.lower():
          return Command(goto="rate_limit_handler", update={...})
      elif "not found" in error_msg.lower():
          return Command(goto="data_recovery", update={...})

  You can also check the exception type directly:
      if isinstance(error.error, RateLimitError):
          ...

COMBINING interrupt() WITH RETRY EXHAUSTION
===========================================

  When retries are exhausted and the error_handler needs human input:

      def error_handler(state, config, error):
          llm_explanation = llm.invoke([...])  # Humanize the error
          human_answer = interrupt(
              f"Node '{error.node}' failed after {state.retry_count} retries.
               Error: {error.error}. Take over?"
          )
          if human_answer:
              return Command(goto="manual_override")
          return Command(goto="give_up")

  The interrupt freezes the graph. A separate invoke() call with
  Command(resume=True/False) unblocks it. Requires a checkpointer.

  LLM in interrupt prompts:
    Use the LLM to pre-format the human-facing message so the
    interrupt prompt is clear and actionable.

WHEN TO USE ADVANCED RETRY
==========================

  Use advanced retry when:
    - Your service has multiple distinct error types
    - Rate limits require exponential backoff
    - You need jitter for multi-worker deployments
    - Human escalation is part of the recovery flow
    - LLM-generated error explanations improve UX

  Do NOT use when:
    - Simple success/fail with no recovery needed
    - The node is purely computational (no network)
    - Retrying always fails (use error_handler alone)
    - The operation is cheap and doesn't benefit from retries

NEXT STEPS
==========

  Step 6.2: Execution Introspection (runtime)
"""
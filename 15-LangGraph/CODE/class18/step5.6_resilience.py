"""
Phase 5 / Step 5.6: Resilience (Retry, Error Handling, Idempotency + LLM)

Problem from Step 5.5:
  Time travel gives you debugging tools, but if a node fails
  (API timeout, rate limit, bad input), the graph crashes. There
  is no automatic retry, no recovery path, and no way to safely
  re-execute nodes that might have already partially completed.

Solution:
  - RetryPolicy: automatically retry a node N times with backoff
  - error_handler: catch exceptions and route to a recovery node
  - Idempotent node design: make nodes safe to re-execute

  Additionally, we integrate an LLM so that:
  - The "flaky API" actually calls a real LLM on success
  - The error handler uses LLM to humanize and explain errors
  - The fallback node uses LLM to generate substitute content
  - The success node uses LLM to summarize the final result

What problem it solves:
  Network flakiness happens. API rate limits happen. Database errors
  happen. Without resilience, a single failure kills the entire graph.
  With retry policies and error handlers, the graph recovers gracefully.

Key imports:
  - from langgraph.types import RetryPolicy
      Attach to add_node(): builder.add_node("node", fn,
      retry_policy=RetryPolicy(max_attempts=3))

  - from langchain_google_genai import ChatGoogleGenerativeAI
      LLM used in the API call, error handler, fallback, and summary.

  - Command(goto="recovery_node") in error_handler
      When a node fails, the error handler returns a Command
      to redirect the graph to a recovery path.

Key patterns:
  - RetryPolicy: transient failures (network, rate limits)
  - error_handler: permanent failures (bad input, logic errors)
  - Idempotency: safe re-execution after checkpoint resume
"""

import os
import random
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.types import RetryPolicy, Command
from langgraph.errors import NodeError
from pydantic import BaseModel

load_dotenv()


# ============================================================
# STEP 1: Define State Schema
# ============================================================
class State(BaseModel):
    """State for an LLM API call pipeline with resilience.

    Fields:
      - counter: tracks how many times the flaky node ran
      - data: the result from the LLM API call or fallback
      - error: any error message captured
      - recovered: whether the recovery path was taken
      - step: tracks which step we are on
      - messages: conversation history for LLM interaction
      - result: the final outcome message
      - analysis: LLM-generated analysis of error or final result
    """
    counter: int = 0
    data: str = ""
    error: str = ""
    recovered: bool = False
    step: int = 0
    messages: Annotated[list, add_messages] = []
    result: str = ""
    analysis: str = ""


# ============================================================
# STEP 2: Define a Flaky Node (fails randomly, calls LLM on success)
# ============================================================
class FlakyAPIError(Exception):
    """Custom exception for simulated flaky API failures."""
    pass


def flaky_api_call(state: State) -> State:
    """Node: simulates an LLM API call that randomly fails.

    60% chance of failure (network timeout / rate limit).
    On success, calls a real LLM to generate response data.
    This demonstrates:
      1. RetryPolicy retrying the node multiple times
      2. LLM integration on successful calls
      3. Eventually succeeding after enough retries
    """
    state.counter += 1
    state.step += 1
    print(f"  [flaky_api_call] Attempt #{state.counter}")

    if random.random() < 0.6:
        # Simulate a transient network error
        raise FlakyAPIError(f"Network timeout / rate limit (attempt {state.counter})")

    # SUCCESS: call a real LLM to generate the API response
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )

    response = llm.invoke([HumanMessage(content="Write a brief two-sentence summary about the importance of resilience in software systems.")])
    llm_data = response.content
    if isinstance(llm_data, list):
        llm_data = " ".join(
            t.get("text", "") for t in llm_data if isinstance(t, dict)
        )
    state.data = llm_data
    state.messages.append(AIMessage(content=llm_data))
    print(f"  [flaky_api_call] SUCCESS on attempt {state.counter}")
    print(f"  [flaky_api_call] LLM response: {llm_data}")
    return state


# ============================================================
# STEP 3: Define an Error Handler (with LLM)
# ============================================================
def handle_flaky_error(state: State, config, error: NodeError) -> Command:
    """Error handler: routes to recovery when retries are exhausted.

    Uses the LLM to generate a human-readable explanation of the
    error and the chosen recovery strategy.

    This is called after ALL retry attempts are exhausted.
    """
    state.step += 1
    print(f"  [error_handler] Retries exhausted. Error: {error.error}")

    # Use LLM to explain the error
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    prompt = HumanMessage(content=f"An LLM API call failed after multiple retries with this error: '{error.error}'. Explain why this happened and what recovery strategy would be appropriate. Keep it to 2 sentences.")
    response = llm.invoke([prompt])
    llm_explanation = response.content
    if isinstance(llm_explanation, list):
        llm_explanation = " ".join(
            t.get("text", "") for t in llm_explanation if isinstance(t, dict)
        )
    state.analysis = llm_explanation
    state.messages.append(AIMessage(content=llm_explanation))
    print(f"  [error_handler] LLM analysis: {llm_explanation}")

    # Inspect the error type for routing
    if "timeout" in str(error.error).lower():
        print(f"  [error_handler] Routing to fallback data (LLM will generate substitute)")
        return Command(
            goto="fallback_node",
            update={"error": str(error.error), "recovered": True},
        )
    else:
        print(f"  [error_handler] Routing to escalation")
        return Command(
            goto="escalation_node",
            update={"error": f"Escalated: {str(error.error)}"},
        )


def fallback_node(state: State) -> State:
    """Node: uses LLM to generate fallback data when the API fails."""
    state.step += 1
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    prompt = HumanMessage(content="The primary LLM API is unavailable due to a network timeout. Generate a brief fallback response about resilience in software systems that can serve as substitute data.")
    response = llm.invoke([prompt])
    fallback_data = response.content
    if isinstance(fallback_data, list):
        fallback_data = " ".join(
            t.get("text", "") for t in fallback_data if isinstance(t, dict)
        )
    state.data = fallback_data
    state.recovered = True
    state.messages.append(AIMessage(content=f"[FALLBACK] {fallback_data}"))
    print(f"  [fallback_node] LLM fallback data: {fallback_data}")
    return state


def escalation_node(state: State) -> State:
    """Node: handles escalated errors with LLM-generated message."""
    state.step += 1
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    response = llm.invoke([HumanMessage(content=f"Generate a brief alert message for an escalated error: {state.error}")])
    alert_msg = response.content
    if isinstance(alert_msg, list):
        alert_msg = " ".join(
            t.get("text", "") for t in alert_msg if isinstance(t, dict)
        )
    state.result = f"ALERT: {alert_msg}"
    state.recovered = False
    state.messages.append(AIMessage(content=state.result))
    print(f"  [escalation_node] {state.result}")
    return state


# ============================================================
# STEP 4: Build the Graph
# ============================================================
def success_node(state: State) -> State:
    """Node: final processing + LLM summary after API call or fallback."""
    state.step += 1
    if not state.data:
        state.data = "No data"
    state.result = f"Completed with data: {state.data}"

    # Use LLM to generate a final summary
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=os.environ["GOOGLE_API_KEY"],
    )
    prompt_text = f"Summarize this completed operation: data=\"{state.data}\", recovered={state.recovered}. One sentence."
    response = llm.invoke([HumanMessage(content=prompt_text)])
    summary = response.content
    if isinstance(summary, list):
        summary = " ".join(
            t.get("text", "") for t in summary if isinstance(t, dict)
        )
    state.analysis = summary
    state.messages.append(AIMessage(content=summary))
    if state.recovered:
        state.result += " (recovered via fallback)"
    print(f"  [success_node] {state.result}")
    print(f"  [success_node] LLM summary: {summary}")
    return state


def build_graph() -> StateGraph:
    """Compile the graph with retry policies and error handlers.

    - RetryPolicy handles transient failures (automatic retry)
    - error_handler routes to recovery when retries are exhausted
    - LLM is used at multiple stages: API call, error analysis,
      fallback generation, and final summary
    """
    builder = StateGraph(State)

    # Attach a retry policy AND error handler to the flaky node
    builder.add_node(
        "flaky_api",
        flaky_api_call,
        retry_policy=RetryPolicy(max_attempts=5),
        error_handler=handle_flaky_error,
        
    )

    # Nodes for recovery and success paths
    builder.add_node("success_node", success_node)
    builder.add_node("fallback_node", fallback_node)
    builder.add_node("escalation_node", escalation_node)

    # Define the flow
    builder.add_edge(START, "flaky_api")
    # Success path
    builder.add_edge("flaky_api", "success_node")
    # The error_handler redirects to fallback or escalation
    builder.add_edge("fallback_node", "success_node")
    builder.add_edge("escalation_node", END)
    builder.add_edge("success_node", END)

    return builder.compile()


# ============================================================
# STEP 5: Run the Demo
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("DEMONSTRATION: Resilience (Retry, Error Handling, LLM)")
    print("=" * 60)
    print()

    # Test 1: RetryPolicy - flaky node that eventually succeeds
    print(">>> Test 1: RetryPolicy (flaky node eventually succeeds)")
    print("    Node has 60% failure rate, max_attempts=5")
    print("    On success, LLM generates real API response content")
    print()

    random.seed(123)  # May or may not succeed depending on random sequence
    app = build_graph()

    result1 = app.invoke(
        {"counter": 0, "data": "", "error": "", "recovered": False,
         "step": 0, "messages": [], "result": "", "analysis": ""},
        config={"configurable": {"thread_id": "retry_test_1"}},
    )

    print(f"\n  Final counter (attempts): {result1['counter']}")
    print(f"  Final data: {result1['data']}")
    print(f"  Recovered via fallback: {result1['recovered']}")
    print(f"  LLM summary: {result1['analysis']}")
    print()

    # Test 2: Error handler - when retries are exhausted
    print(">>> Test 2: Error Handler (retries exhausted -> LLM fallback)")
    print("    Using seed where node always fails")
    print()

    # Force all attempts to fail by seeding with known-bad random sequence
    random.seed(999)  # This seed tends to produce more failures

    # Rebuild graph fresh (no checkpointer, so no state carries over)
    app2 = build_graph()

    result2 = app2.invoke(
        {"counter": 0, "data": "", "error": "", "recovered": False,
         "step": 0, "messages": [], "result": "", "analysis": ""},
        config={"configurable": {"thread_id": "retry_test_2"}},
    )

    print(f"\n  Final counter (attempts): {result2['counter']}")
    print(f"  Final data: {result2['data']}")
    print(f"  Error captured: {result2['error']}")
    print(f"  Recovered via fallback: {result2['recovered']}")
    print(f"  LLM analysis: {result2['analysis']}")
    print()

    # Test 3: Idempotency demonstration
    print(">>> Test 3: Idempotency check")
    print("    Nodes should be safe to re-execute")
    print()
    print("  The flaky_api_call node is NOT idempotent:")
    print("    - It increments counter on each call")
    print("    - Re-execution changes the counter value")
    print()
    print("  To make it idempotent, you would:")
    print("    - Accept a request_id and check if it was already processed")
    print("    - Return the cached result for duplicate requests")
    print("    - Use the store to track processed request_ids")
    print()
    print("  Idempotent node example:")
    print("    def idempotent_charge(state):")
    print("        # Check if we already charged this request")
    print("        if store.get(('charges', state.request_id)):")
    print("            return state  # Already processed, no-op")
    print("        charge_customer(state.request_id)")
    print("        store.put(('charges', state.request_id), {'charged': True})")
    print("        return state")
    print()
    print("  LLM idempotency note:")
    print("    When using LLMs, you can cache responses by request_id")
    print("    in the store. If the node re-executes, check the store")
    print("    first and return the cached LLM response instead of")
    print("    calling the API again.")


"""
=================================================================
API REFERENCE & DESIGN NOTES
=================================================================

RETRY POLICY
============

  RetryPolicy is attached to a node at compile time:

      from langgraph.types import RetryPolicy

      retry = RetryPolicy(max_attempts=3, backoff="exponential")
      builder.add_node("flaky_node", my_fn, retry_policy=retry)

  Parameters:
    - max_attempts: total number of attempts (including the first)
    - backoff: "exponential" (default) or "constant"
    - base_delay: initial delay in seconds (default 1.0)
    - max_delay: maximum delay cap (default 60.0)
    - jitter: add randomness to prevent thundering herd

  Behavior:
    - If the node raises an exception, it is automatically retried
    - Exponential backoff: 1s, 2s, 4s, 8s, ... (with jitter)
    - After max_attempts, the error_handler is called (if defined)

ERROR HANDLERS
==============

  An error handler is a function with signature:
      def handle_error(state, config, error: NodeError) -> Command

  It receives:
    - state: the current state
    - config: the runnable config
    - error: a NodeError containing the exception

  It returns a Command that redirects the graph:
      Command(goto="recovery_node", update={"field": "value"})

  The error_handler is attached alongside the node:
      builder.add_node("node", fn,
        retry_policy=RetryPolicy(max_attempts=3),
        error_handler=handle_error)

  If no error_handler is defined and retries are exhausted,
  the exception propagates up and the graph fails.

  LLM in error handlers:
    Use an LLM to generate human-readable explanations of errors,
    classify error types, or draft fallback responses. This makes
    the recovery path more informative and user-friendly.

IDEMPOTENCY
===========

  An idempotent node produces the same result no matter how
  many times it is executed with the same input. This is critical
  for nodes that interact with external systems:

    - Charging a credit card: use a request_id, check before charging
    - Sending an email: check a sent-mail store before sending
    - Writing to a database: use INSERT IF NOT EXISTS
    - Calling an API: use idempotency keys (Stripe, OpenAI, etc.)

  In LangGraph, nodes may re-execute after:
    - A retry (retry policy)
    - A checkpoint resume (process restart)
    - A time-travel replay (Step 5.5)

  If a node charges $10 to a credit card and re-executes, the
  customer gets charged $20. Idempotency prevents this.

  Pattern:
      def charge_customer(state):
          req_id = state.request_id
          # Check if already processed
          if get_from_store(("charges", req_id)):
              return state  # No-op, already done
          # Charge and record
          stripe.Charge.create(amount=10, idempotency_key=req_id)
          put_to_store(("charges", req_id), {"status": "charged"})
          return state

  LLM idempotency:
    LLM calls are non-deterministic and costly. To make them
    idempotent, cache the LLM response by request_id in the store.
    If the node re-executes, return the cached response:
      def llm_node(state):
          req_id = state.request_id
          cached = store.get(("llm_cache", req_id))
          if cached:
              state.data = cached["response"]
              return state
          response = llm.invoke(prompt)
          store.put(("llm_cache", req_id), {"response": response.content})
          state.data = response.content
          return state

WHEN TO USE RETRY POLICIES
==========================

  Use RetryPolicy when:
    - The node calls external APIs (rate limits, network timeouts)
    - The node might hit transient database errors
    - The failure is temporary and worth retrying

  Do NOT use RetryPolicy when:
    - The error is permanent (bad input, 404, auth failure)
    - Retrying would cause side effects (double charge)
    - The operation is expensive and retries are costly

WHEN TO USE ERROR HANDLERS
==========================

  Use error_handler when:
    - You want a graceful fallback (cached answer, default value)
    - You need to alert a human or log the error
    - You want to route to a different path based on error type
    - RetryPolicy alone is insufficient

  Do NOT use error_handler when:
    - The error should crash the graph (fail-fast behavior)
    - You only need logging (use Python's logging module)

NEXT STEPS
==========

  Step 6.1: Retry Policies and Error Handlers (advanced patterns)
  Step 6.2: Execution Introspection (runtime)
"""
# About Project — Category 1: Customer Support Email Triage

> **In one line (for non-technical readers):** It's an AI assistant that reads customer support emails, figures out what the customer wants (password help, a bug, a billing issue, a feature request, or an emergency), writes a helpful reply using your help docs, and asks a human to approve risky replies before sending. It remembers each conversation and can be paused/resumed, and it's reachable from a web page, an AI chat tool, or a chat window.

## 1. Problem This Project Solves

Customer support inboxes receive hundreds of emails per day with wildly different
intents — password resets, bug reports, billing disputes, feature requests, and
urgent outages. Manually triaging each one is slow, error-prone, and does not
scale. Support agents waste time reading, classifying, and routing instead of
solving.

**Category 1 solves this by building an automated email-triage agent** that:

- Reads an incoming email.
- Classifies its intent (question / bug / billing / feature / complex) and urgency.
- Routes it to the right handler (documentation search, bug tracker, human review, or direct reply).
- Drafts a context-aware reply using retrieved documentation.
- Pauses for human approval on high-risk / high-urgency cases (billing, critical).
- Persists conversation state across requests so a thread can be resumed later.

---

## 2. Why We Created This Project

This is the **first category of the LangGraph learning roadmap**. Its purpose is to
establish the foundational mental model of LangGraph before moving to memory,
streaming, and production topics:

- How to think in **graphs** (nodes, edges, state, reducers).
- How to use both the **Graph API** (`StateGraph`, `Command`, `interrupt`) and the
  **Functional API** (`@entrypoint`, `@task`) for the same problem.
- How to expose a graph over **HTTP (FastAPI)** and **MCP (FastMCP)** so any
  client (browser, LLM, IDE) can drive it.
- How to give it a **UI (Streamlit)** without building a full frontend.

It is deliberately a "mid-level" project rather than a toy: it combines four
technologies (LangGraph + FastAPI + FastMCP + Streamlit) so learners see how an
agent becomes a real service, not just a script.

---

## 3. Real-World Problem Being Solved

**Scenario:** A SaaS company's support team receives 500+ emails/day. Each email
must be classified, routed, and answered. Doing this by hand takes 2-3 minutes per
email → 15-25 hours/day of agent time, with inconsistent quality and missed
escalations.

**What this project delivers:**

- **Automated classification** of intent + urgency using an LLM (Gemini).
- **Smart routing** — questions/features search the knowledge base; bugs create
  tickets; billing/critical cases escalate to a human.
- **Context-aware drafting** — replies are generated from retrieved docs, not
  generic templates.
- **Human-in-the-loop** — high-risk replies never ship without approval.
- **Stateful threads** — a partially processed email can be resumed later
  (crash recovery, multi-round approval).
- **Multi-channel access** — REST API for apps, MCP for LLM clients (Claude,
  Cursor, Gemini CLI), Streamlit for humans.

---

## 4. Why We Implemented It This Way

| Decision                                      | Rationale                                                                                                                             |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| **TypedDict state + reducers**                | LangGraph's native model; `add_messages` handles message accumulation correctly; `Overwrite`/private schemas keep internals hidden.   |
| **`Command` instead of conditional edges**    | Combines state update + routing in one return; cleaner than separate `add_conditional_edges`.                                         |
| **Store raw data in state, format on demand** | Keeps state serializable and lets different nodes format the same data differently; prompts can change without breaking state schema. |
| **`interrupt()` for human review**            | Persists state and waits indefinitely; supports approval/edit/reject flows; re-runs idempotently.                                     |
| **Gemini 3.1 Flash Lite only**                | Consistent, cheap, fast LLM across all categories; structured output via `with_structured_output`.                                    |
| **FastAPI as the backend**                    | Auto Swagger docs, Pydantic validation, dependency injection, async-ready, easy Docker deployment.                                    |
| **FastMCP (not raw MCP SDK)**                 | Higher-level framework with composition, auth, transforms, and deployment; created the high-level API adopted by the SDK.             |
| **Streamlit for UI**                          | Runnable in minutes, no frontend build step; enough for chat/forms/tables/approvals.                                                  |
| **In-memory defaults + optional Postgres**    | Runs offline for learning; production path is a config change.                                                                        |
| **Modular file layout**                       | Graph / backend / MCP / UI separated so each concern is independently testable and teachable.                                         |

---

## 5. Use Cases

1. **Learning LangGraph end-to-end** — this is the reference implementation for
   Category 1; every later category builds on these patterns.
2. **Customer support automation** — drop-in triage for any SaaS support inbox.
3. **Approval-gated agents** — template for any agent that must pause for human
   sign-off before taking a destructive action (sending email, deleting data, etc.).
4. **Multi-channel agent serving** — same agent exposed as REST + MCP + UI,
   demonstrating how one graph powers web, LLM, and human interfaces.
5. **Crash recovery / long-running workflows** — checkpointed state enables
   resume after process restarts.

---

## 6. Architecture Summary

```
Email (input) -> read_email -> classify_intent (Gemini structured output)
   -> search_documentation / bug_tracking / human_review / draft_response
   -> (draft_response -> human_review if high/critical)
   -> send_reply (simulated) -> END

State: EmailAgentState (TypedDict) with InputState/OutputState schemas.
Persistence: InMemorySaver (dev) / PostgresSaver (prod).
Backend: FastAPI (REST) + FastMCP (MCP tools/resources) + Streamlit (UI).
```

---

## 7. Files in This Category

See the teaching order in the project roadmap. Key files:

- `graph/category1_email_triage_graph.py` — Graph API implementation.
- `graph/category1_functional_workflow.py` — Functional API implementation (same problem).
- `backend/` — FastAPI models, deps, routers, app.
- `mcp_server/category1_mcp_server.py` — FastMCP server.
- `ui/category1_ui_app.py` — Streamlit UI.
- `demo_test.md` — Demo data for testing.
- `langgraph.json` — LangGraph project config.
  PY

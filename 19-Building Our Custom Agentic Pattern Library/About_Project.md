# About Project — Category 2: Workflows & Agents

> **In one line (for non-technical readers):** This project shows the five standard ways to chain AI steps together (like an assembly line, a fan-out, a router, a planner with workers, and a writer-with-editor loop) plus a math-solving AI assistant that can call calculator tools, all served as a web app and an AI-tool interface.

## 1. Problem Solved
Developers repeatedly re-implement the same LLM workflow shapes and the ReAct tool-calling loop. This project provides canonical, reusable patterns.

## 2. Why Created
Category 2 of the LangGraph roadmap: teach workflow patterns and agents, exposing them over FastAPI + FastMCP + Streamlit.

## 3. Real-World Problem
Building agents from scratch leads to inconsistent, buggy orchestration. Standard patterns (chaining, parallelism, routing, orchestrator-worker, evaluator-optimizer) solve 80% of use cases.

## 4. Implementation Rationale
- Each pattern is a separate compiled graph (testable in isolation).
- Arithmetic agent uses `ToolNode` + `bind_tools` + conditional edges.
- Approval-gated `send_email` tool demonstrates HITL inside an agent.
- Gemini 3.1 Flash Lite for all LLM calls.

## 5. Use Cases
- Content generation pipelines (outline→draft→polish).
- Multi-format content (joke/story/poem in parallel).
- Request routing to specialized handlers.
- Report generation (plan→workers→synthesize).
- Quality-gated generation (generate→grade→regenerate).
- Tool-using assistants (math, email).

## 6. Files
See teaching order in the roadmap. Key files: `graph/category2_workflows_graph.py`, `graph/category2_arithmetic_agent_graph.py`, `backend/`, `mcp_server/`, `ui/`, `demo_test.md`.

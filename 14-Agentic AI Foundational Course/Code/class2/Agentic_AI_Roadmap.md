# Agentic AI Engineer Roadmap

> **Prerequisite**: You are already a complete Generative AI engineer with solid Python, FastAPI, Pydantic, Git, Docker, and hands-on experience building RAG with Postgres + PGVector from scratch.  
> **Goal**: Become a production-grade Agentic AI engineer who can design, build, deploy, and operate autonomous agent systems.  
> **Updated for**: 2026 industry standards and latest LangChain ecosystem.

---

## Table of Contents

1. [Phase 0 — Prerequisite Self-Check](#phase-0--prerequisite-self-check)
2. [Phase 1 — Agentic AI Mindset & Foundations](#phase-1--agentic-ai-mindset--foundations)
3. [Phase 2 — Agent Frameworks (LangChain Deep Dive)](#phase-2--agent-frameworks-langchain-deep-dive)
4. [Phase 3 — LangGraph for Production Agents](#phase-3--langgraph-for-production-agents)
5. [Phase 4 — Multi-Agent Orchestration](#phase-4--multi-agent-orchestration)
6. [Phase 5 — Agent Persistence, Memory & State Management](#phase-5--agent-persistence-memory--state-management)
7. [Phase 6 — Tools, MCP, A2A & External Integrations](#phase-6--tools-mcp-a2a--external-integrations)
8. [Phase 7 — Evaluation, Observability & Testing](#phase-7--evaluation-observability--testing)
9. [Phase 8 — Agent Deployment & Infrastructure](#phase-8--agent-deployment--infrastructure)
10. [Phase 9 — Advanced Agent Patterns & Safety](#phase-9--advanced-agent-patterns--safety)
11. [Phase 10 — Specialization & Portfolio](#phase-10--specialization--portfolio)
12. [Phase 11 — Future Technologies (2026+)](#phase-11--future-technologies-2026)

---

## Phase 0 — Prerequisite Self-Check

Before starting, verify you have these foundations. If any are missing, master them first.

### You Should Already Know

| Area                     | Skills Required                                                                         |
| ------------------------ | --------------------------------------------------------------------------------------- |
| **Python**               | Advanced: decorators, context managers, async/await, typing, dataclasses                |
| **APIs**                 | FastAPI, Pydantic v2, request/response cycles, dependency injection                     |
| **Databases**            | Postgres, SQLAlchemy, connection pooling                                                |
| **Vector DBs**           | PGVector, embeddings, similarity search, hybrid search                                  |
| **LLMs**                 | OpenAI/Anthropic APIs, token counting, context windows, temperature, streaming          |
| **RAG**                  | Document loaders, text splitters, chunking strategies, re-ranking, retrieval evaluation |
| **DevOps**               | Docker, Docker Compose, basic CI/CD, Git branching, environment management              |
| **Software Engineering** | testing (pytest), logging, error handling                                               |

### Real Validation Project

Build from scratch (no frameworks):

1. A FastAPI chatbot that maintains conversation history in Postgres
2. A RAG system using PGVector for semantic search
3. A simple evaluator that tests retrieval quality

If you can build all three, you are ready for Phase 1.

---

## Phase 1 — Agentic AI Mindset & Foundations

### Objective

Understand what makes agentic AI fundamentally different from generative AI, and internalize the agentic design patterns.

### Topics

#### 1.1 What Makes AI "Agentic"?

- **Reactive vs Proactive**: Generative AI waits for prompts; agentic AI pursues goals
- **Autonomy spectrum**: From assistive (GenAI) → partial (agentic workflows) → full (autonomous agents)
- **The agentic cycle**: Perceive → Reason → Act → Learn (repeat)
- **Agency definition**: Ability to act within boundaries to achieve goals

**Real Exercise:** Take a GenAI chatbot you built. List 5 things it cannot do that an agentic version could. For each, explain what architectural change is needed.

#### 1.2 Core Agentic Concepts

- **Tools**: External capabilities agents can call
- **Memory**: Short-term (conversation) vs long-term (persistent knowledge)
- **Planning**: Decomposing goals into executable steps
- **Reflection**: Self-evaluating output quality
- **Grounding**: Tying actions to real-world data/tools
- **Guardrails**: Safety constraints on agent behavior

**Real Exercise:** Design an agent for "personal finance manager." List 10 tools it needs, 3 types of memory it should maintain, and 5 guardrails for safety.

#### 1.3 Agent Design Patterns

Study these foundational patterns:

- **ReAct (Reason + Act)**: Interleave reasoning traces with tool actions
- **Chain-of-Thought (CoT)**: Break reasoning into explicit steps
- **Plan-and-Execute**: Create full plan first, then execute
- **Reflection**: Generate → Critique → Refine loop
- **Self-Ask**: Agent asks itself sub-questions before answering

**Real Exercise:** Implement ReAct from scratch using only OpenAI API and Python. No frameworks.

```python
# Minimal ReAct implementation:
# 1. System prompt with ReAct format
# 2. Parse model output for "Thought:", "Action:", "Observation:"
# 3. Execute action, feed result back
# 4. Loop until "Final Answer:"
```

#### 1.4 The Agent Improvement Loop

- Build → Trace → Evaluate → Iterate
- Why debugging agents is different from debugging traditional software
- Non-determinism as a first-class concern

---

## Phase 2 — Agent Frameworks (LangChain Deep Dive)

### Objective

Master LangChain's agent abstractions and understand when to use them vs building from scratch.

### Topics

#### 2.1 LangChain Architecture Deep Dive

- **LCEL (LangChain Expression Language)**: `|` operator for composing chains
- **Runnables**: The universal interface for all LangChain components
- **Callbacks**: Hooks for tracing, logging, streaming
- **Config**: Managing secrets, environments, and model parameters

**Real Exercise:** Build a chain using only LCEL primitives:

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

chain = ChatPromptTemplate.from_template("Q: {question}\nA:") | ChatOpenAI() | StrOutputParser()
```

#### 2.2 Prompt Engineering for Agents

- System prompts vs user prompts in agent contexts
- Few-shot examples for tool selection
- Output parsing for structured tool calls
- Prompt caching (Anthropic prompt caching, OpenAI)
- Middleware for dynamic prompt injection

**Real Exercise:** Design a system prompt for a research agent that forces it to:

1. State what it knows
2. Identify what it needs to find
3. Plan 3 search queries
4. Synthesize findings

#### 2.3 LangChain Agents

- `create_react_agent`: The standard ReAct pattern
- `create_structured_chat_agent`: For tools with complex schemas
- `create_openai_functions_agent`: OpenAI-specific tool calling
- `AgentExecutor`: The runtime that executes agent loops
- **Agent = Model + Harness** (prompt + tools + middleware)

**Real Exercise:** Build an agent with 5 tools:

- Web search
- Calculator
- Python REPL
- Current time
- Weather API

Make it autonomously solve: _"What will the temperature be in Paris 3 days from now, and what's 15% of 200?"_

#### 2.4 LangChain Tools

- Built-in tools: `DuckDuckGoSearchRun`, `PythonREPL`, `RequestsGetTool`
- Creating custom tools: Python functions with type hints
- Tool configuration: descriptions, parameters, return types
- Toolkits: Pre-bundled sets of related tools

**Real Exercise:** Create a custom tool that:

1. Accepts a company name
2. Fetches their latest SEC filing from SEC EDGAR API
3. Returns the filing date and first 500 characters

#### 2.5 Memory in LangChain

- `ConversationBufferMemory`: Full history
- `ConversationSummaryMemory`: Compressed history
- `ConversationBufferWindowMemory`: Last N messages
- `ConversationSummaryBufferMemory`: Hybrid approach
- Integration with LangGraph checkpointing

**Real Exercise:** Build a support chatbot that remembers:

- User's name and account type (loaded at startup)
- Last 5 conversation turns
- A summary of conversations older than 5 turns

---

## Phase 3 — LangGraph for Production Agents

### Objective

Transition from LangChain's high-level agents to LangGraph's low-level control for production systems.

### Topics

#### 3.1 LangGraph Fundamentals

- **StateGraph**: The graph container
- **State**: TypedDict with reducers (how state updates)
- **Nodes**: Functions that read state, execute logic, return partial updates
- **Edges**: Transitions (unconditional `add_edge`, conditional `add_conditional_edges`)
- **Compilation**: `graph.compile()` creates a runnable

**Real Exercise:** Build a 3-node graph:

1. `input_node`: Accepts user query
2. `process_node`: Calls an LLM to process the query
3. `output_node`: Formats the response

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict

class State(TypedDict):
    query: str
    response: str

def process(state):
    return {"response": f"Processed: {state['query']}"}

graph = StateGraph(State)
graph.add_node("process", process)
graph.add_edge("input", "process")
graph.add_edge("process", END)
app = graph.compile()
```

#### 3.2 State Management

- **Annotated TypedDict**: Defining state schemas with reducers
- **Reducers**: `add_messages` (append), default (overwrite), custom reducers
- **Partial state updates**: Nodes return only what they change
- **State inspection**: Reading full state at any point

**Real Exercise:** Design a customer support agent state schema:

```python
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    current_intent: str
    order_id: str | None
    escalation_required: bool
    tool_call_count: int
```

#### 3.3 Checkpointing & Persistence

- **MemorySaver**: In-memory checkpointing (development)
- **SqliteSaver**: Local file-based persistence
- **PostgresSaver**: Production-grade persistence
- **Thread-based state**: Isolate conversations by thread_id
- **Resumability**: Restart agents from checkpoints

**Real Exercise:**

1. Build an agent that runs 5 tool calls
2. Kill the process after 3 calls
3. Restart — verify it resumes from checkpoint 3, not from scratch

#### 3.4 Human-in-the-Loop

- **Interrupts**: Pause execution for human input
- **Command handlers**: `Command(resume=[...])` to continue
- **Approval gates**: Human must approve before sensitive actions
- **State editing**: Modify state during human review

**Real Exercise:** Build a financial agent that:

1. Plans to transfer $10,000
2. Automatically pauses for human approval
3. Human approves or modifies the amount
4. Agent continues with the approved plan

#### 3.5 Streaming

- **Token streaming**: `stream_mode="messages"` for real-time output
- **State streaming**: `stream_mode="updates"` for node transitions
- **Custom stream handlers**: React to intermediate steps
- **Type-safe streaming**: Full type hints on streamed values

**Real Exercise:** Build a frontend that shows:

1. User message appearing
2. Agent "thinking" (reasoning traces)
3. Tool call being made (with loading spinner)
4. Tool result returning
5. Final response streaming token-by-token

---

## Phase 4 — Multi-Agent Orchestration

### Objective

Build systems where multiple specialized agents collaborate to solve complex tasks.

### Topics

#### 4.1 Multi-Agent Patterns in LangChain

| Pattern        | Description                                  | Best For                                       |
| -------------- | -------------------------------------------- | ---------------------------------------------- |
| **Supervisor** | Central agent routes to specialists          | Complex workflows with clear domain boundaries |
| **Handoffs**   | Agents transfer control via tool calls       | Sequential expert escalation                   |
| **Subagents**  | Main agent spawns isolated subagents         | Parallel research, fan-out tasks               |
| **Skills**     | On-demand knowledge loading                  | Single agent, domain-specific variations       |
| **Router**     | Simple routing based on input classification | Fast triage, low-latency routing               |

**Real Exercise — Supervisor Pattern:**
Build a 3-agent customer support system:

- **Triage Agent**: Classifies issue type (billing, technical, sales)
- **Billing Agent**: Handles refunds, charges, invoices
- **Technical Agent**: Handles bugs, outages, feature requests

```python
supervisor = create_agent(
    model="gpt-4o",
    tools=[billing_agent_tool, technical_agent_tool],
    system_prompt="Route to the appropriate specialist."
)
```

#### 4.2 Multi-Agent Communication

- **Shared state**: All agents read/write the same state (LangGraph)
- **Message-based**: Agents communicate via message passing (CrewAI)
- **Handoff protocol**: Structured transfer of context between agents
- **Context preservation**: Ensuring agents receive complete history

**Real Exercise:** Build a handoff flow:

1. Support agent receives issue
2. Support agent → handoff to Billing agent (with full conversation history)
3. Billing agent resolves issue
4. Billing agent → handoff back to Support agent
5. Support agent confirms resolution with user

#### 4.3 Parallel Execution

- **Fan-out**: Spawn multiple agents simultaneously
- **Aggregation**: Collect and synthesize results
- **Race conditions**: Handling competing agents
- **Timeouts**: Preventing hung subagents

**Real Exercise — Parallel Research:**
Build a research agent that:

1. Spawns 3 subagents to research the same topic from different sources
2. Each subagent returns a summary
3. Main agent synthesizes the three summaries into one report

```python
from langgraph.graph import StateGraph
from concurrent.futures import ThreadPoolExecutor

def research_worker(state, source):
    # Each worker searches a different source
    return {"findings": [...]}

def fan_out(state):
    with ThreadPoolExecutor() as executor:
        results = list(executor.map(
            lambda s: research_worker(state, s),
            ["web", "arxiv", "internal_db"]
        ))
    return {"findings": results}
```

#### 4.4 LangGraph Multi-Agent Patterns

- **Subagents as tools**: Main agent calls subagents via tool calls
- **Send API**: Dynamically route to different agents based on state
- **Scatter-gather**: Distribute work, collect results

**Real Exercise:** Build a coding agent system:

- **Planner Agent**: Breaks down coding task into steps
- **Coder Agent**: Writes code in sandbox
- **Reviewer Agent**: Reviews code for bugs and style
- **Main Agent**: Orchestrates the cycle until tests pass

---

## Phase 5 — Agent Persistence, Memory & State Management

### Objective

Build agents that remember, resume, and maintain context across sessions and failures.

### Topics

#### 5.1 Memory Architectures

- **Working Memory**: Current task context (within a single run)
- **Short-term Memory**: Conversation history (within a session)
- **Long-term Memory**: Persistent knowledge across sessions
- **Episodic Memory**: Record of past executions and outcomes

**Real Exercise:** Design a memory system for a personal assistant that:

- Remembers user preferences (loaded at startup)
- Maintains conversation context (last 10 turns)
- Summarizes older conversations
- Learns from corrections ("Actually, I prefer meeting notes in bullet points")

#### 5.2 Checkpointing Strategies

- **Step-level checkpointing**: Save after every node execution
- **Selective checkpointing**: Save only critical state
- **State pruning**: Remove old/unnecessary state to save storage
- **Versioned state**: Track state schema changes over time

**Real Exercise:** Implement checkpointing with:

1. SQLite backend
2. Thread-based isolation
3. State versioning (add a version field to state schema)
4. Migration logic for old state formats

#### 5.3 Context Engineering

- **Context window management**: Handling overflow gracefully
- **Summarization middleware**: Compress history before it exceeds limits
- **Relevance filtering**: Inject only contextually relevant memories
- **Token budgeting**: Allocate tokens between system prompt, history, tools, context

**Real Exercise:** Build a summarization middleware:

```python
class SummarizationMiddleware:
    def after_model(self, state):
        if count_tokens(state["messages"]) > 100_000:
            summary = llm.invoke("Summarize this conversation:", state["messages"][:-10])
            state["messages"] = [summary] + state["messages"][-10:]
```

#### 5.4 Cross-Session Memory

- **User profiles**: Persistent user-specific data
- **Entity memory**: Remember people, places, preferences
- **Knowledge graphs**: Structured relationships between entities
- **Vector-based memory**: Semantic search over past interactions

**Real Exercise:** Build a user profile memory system:

1. Extract entities (names, dates, preferences) from conversations
2. Store in a knowledge graph (Neo4j)
3. Retrieve relevant entities at session start
4. Update graph after each conversation

---

## Phase 6 — Tools, MCP, A2A & External Integrations

### Objective

Give agents robust, standardized access to external systems and other agents.

### Topics

#### 6.1 Tool Design Principles

- **Single responsibility**: One tool = one capability
- **Idempotency**: Safe to call multiple times
- **Clear schemas**: Pydantic models for inputs/outputs
- **Error handling**: Structured errors agents can understand
- **Rate limiting**: Respect API limits

**Real Exercise:** Design a tool suite for a travel agent:

1. `search_flights(origin, destination, date)`
2. `book_flight(flight_id, passenger_details)`
3. `search_hotels(location, check_in, check_out)`
4. `get_weather(location, date)`
5. `convert_currency(amount, from_currency, to_currency)`

Each tool must have: description, input schema, output schema, error cases.

#### 6.2 Model Context Protocol (MCP)

- **What is MCP**: Anthropic's open standard for tool integration
- **MCP Servers**: Expose tools/resources/prompts
- **MCP Clients**: Consume MCP servers
- **Transport layers**: stdio, SSE, HTTP

**Real Exercise:**

1. Set up a local MCP server exposing 3 tools (calculator, web search, database query)
2. Connect LangGraph agent to the MCP server
3. Use the tools in an agent workflow

#### 6.3 Agent-to-Agent Protocol (A2A)

- **What is A2A**: Google's open standard for agent communication
- **Agent Cards**: Discoverable agent capabilities
- **Task management**: Create, query, cancel tasks
- **Push notifications**: Async task updates

**Real Exercise:**

1. Build two agents: Research Agent and Writing Agent
2. Research Agent uses A2A to delegate writing tasks
3. Writing Agent returns completed articles
4. Research Agent reviews and requests revisions

#### 6.4 Code Execution & Sandboxes

- **E2B**: Cloud sandboxes for agent code execution
- **Docker**: Local container isolation
- **Pyodide**: Browser-based Python execution
- **Security considerations**: Network isolation, resource limits, timeout enforcement

**Real Exercise:** Build a coding agent that:

1. Receives a coding task
2. Spins up an isolated Docker container
3. Writes and runs tests
4. Iterates on failures
5. Returns working code or error report

#### 6.5 Authentication & Secrets

- **OAuth flows**: Agents authenticating on behalf of users
- **API key management**: Secure storage and rotation
- **Scoped permissions**: Least-privilege access for agents
- **Credential refresh**: Handling token expiration

---

## Phase 7 — Evaluation, Observability & Testing

### Objective

Build production-grade testing and monitoring for non-deterministic agent systems.

### Topics

#### 7.1 Agent Evaluation Fundamentals

- **Why eval is hard**: Non-deterministic outputs, infinite input space
- **Eval types**: Correctness, helpfulness, safety, tool use, latency
- **Eval datasets**: Curated test cases covering edge cases
- **Regression testing**: Ensure fixes don't break existing behavior

**Real Exercise:** Create an evaluation dataset for a customer support agent:

1. 50 test cases covering: refunds, shipping, technical issues, edge cases
2. Each test case has: input, expected tool calls, expected output quality
3. Run evals against 3 model variants (GPT-4o, Claude Sonnet, Gemini)
4. Compare: tool accuracy, response correctness, latency

#### 7.2 LangSmith Evaluation

- **Datasets**: Curated test collections
- **Evaluators**: LLM-as-judge, code-based, human feedback
- **Experiments**: Compare model/prompt/chain variants
- **Online evals**: Evaluate production traffic in real-time
- **Tuned Evaluators**: Auto-generated quality feedback (LangSmith Engine)

**Real Exercise:**

1. Create a dataset of 100 support queries
2. Define 3 evaluators: intent_accuracy, tool_correctness, response_helpfulness
3. Run an experiment comparing 2 prompts + 2 models = 4 configurations
4. Identify the winning configuration
5. Set up online eval on production traffic

#### 7.3 Observability & Tracing

- **Traces**: End-to-end execution records
- **Spans**: Individual steps within a trace
- **Metadata**: Tags, versions, environments
- **Latency breakdown**: Time per LLM call, tool call, node execution
- **Cost tracking**: Token usage and API costs per trace

**Real Exercise:**

1. Instrument an agent with LangSmith tracing
2. Identify the 3 slowest tool calls across 1000 traces
3. Identify the most expensive traces (by token count)
4. Create a dashboard showing: success rate, avg latency, cost per run

#### 7.4 Production Monitoring

- **Dashboards**: Real-time metrics (success rate, latency, error rate)
- **Alerts**: PagerDuty/Slack alerts on degradation
- **Anomaly detection**: Automatic clustering of failure modes
- **Feedback loops**: User feedback → eval datasets → model improvement

**Real Exercise:**

1. Build a monitoring dashboard with: success rate, P50/P99 latency, cost per day, tool failure rate
2. Set up alerts for: success rate < 90%, latency > 30s, cost spike > 2x
3. Implement feedback collection: thumbs up/down on agent responses

#### 7.5 Testing Strategies

- **Unit tests**: Individual nodes, tools, prompts
- **Integration tests**: Full agent workflows
- **Contract tests**: Tool input/output schemas
- **Property-based tests**: Invariant checking across random inputs
- **Adversarial tests**: Red teaming for safety failures

---

## Phase 8 — Agent Deployment & Infrastructure

### Objective

Deploy agents that run reliably at scale with proper infrastructure.

### Topics

#### 8.1 Deployment Patterns

- **Synchronous**: Request → response (chatbots)
- **Asynchronous**: Submit task → poll/notify on completion (research agents)
- **Webhooks**: Push-based notifications
- **Streaming**: Real-time token delivery
- **Batch**: Process queues of tasks

**Real Exercise:** Deploy a customer support agent with:

1. Sync endpoint for chat (streaming response)
2. Async endpoint for research tasks (webhook callback)
3. Health check endpoint
4. Metrics endpoint (Prometheus format)

#### 8.2 Containerization

- **Docker**: Agent runtime in containers
- **Docker Compose**: Multi-service local development
- **Kubernetes**: Production orchestration
- **Resource limits**: CPU, memory, GPU constraints
- **Init containers**: Pre-run setup (DB migrations, model downloads)

**Real Exercise:**

1. Dockerize a LangGraph agent
2. Add health checks and graceful shutdown
3. Deploy to Kubernetes with HPA (horizontal pod autoscaling)
4. Set resource limits and requests

#### 8.3 Scalability

- **Horizontal scaling**: Multiple agent instances behind a load balancer
- **Queue-based**: Decouple submission from execution (Redis, Kafka, SQS)
- **Rate limiting**: Protect downstream APIs
- **Backpressure**: Handle traffic spikes gracefully
- **Cold start optimization**: Pre-warm agent instances

**Real Exercise:**

1. Design a queue-based architecture:
   - API server receives requests
   - Requests go to Redis queue
   - Worker pool processes queue
   - Results stored in Postgres
   - Webhook notifies user on completion

#### 8.4 LangSmith Deployment (Managed)

- **One-command deploy**: `langgraph deploy`
- **Agent Server**: 30+ REST API endpoints
- **Context Hub**: Shared context across agent instances
- **Sandboxes**: Managed code execution environments
- **BYOC**: Bring Your Own Cloud (AWS, Azure, GCP)

**Real Exercise:**

1. Build a Deep Agent with filesystem access
2. Deploy with `langgraph deploy`
3. Test the deployed agent via API
4. Monitor via LangSmith dashboard

#### 8.5 CI/CD for Agents

- **Automated testing**: Run eval suite on every PR
- **Canary deployments**: Gradual rollout with monitoring
- **Rollback**: Quick revert on failure
- **Versioning**: Agent and prompt versioning
- **Feature flags**: Toggle agent behaviors without redeployment

---

## Phase 9 — Advanced Agent Patterns & Safety

### Objective

Handle edge cases, failures, and safety concerns in production agent systems.

### Topics

#### 9.1 Agent Safety & Guardrails

- **Input validation**: Sanitize user inputs
- **Output filtering**: Detect and block harmful outputs
- **PII detection**: Mask sensitive data in inputs/outputs
- **Tool access control**: Restrict which tools agents can use
- **Rate limiting**: Prevent abuse
- **Approval gates**: Human approval for sensitive actions

**Real Exercise:** Implement a guardrail system:

1. PII scanner that masks SSNs, credit cards in inputs/outputs
2. Tool access control matrix (which agent can use which tool)
3. Approval gate for any tool that modifies data (delete, update, send)
4. Rate limiter (max 10 tool calls per minute per user)

#### 9.2 Error Handling & Resilience

- **Retry logic**: Exponential backoff for transient failures
- **Fallback models**: Secondary model if primary fails
- **Circuit breakers**: Stop calling failing services
- **Graceful degradation**: Provide partial results on failure
- **Dead letter queues**: Capture failed tasks for later analysis

**Real Exercise:** Build a resilient agent:

1. Primary: GPT-4o, Fallback: Claude Sonnet, Fallback: Llama 3.1
2. Retry failed tool calls 3 times with exponential backoff
3. After 3 failures, escalate to human with full context
4. Log all failures to a dead letter queue for analysis

#### 9.3 Loop Detection & Timeouts

- **Step limits**: Max iterations per agent run
- **Time limits**: Max wall-clock time
- **Repetition detection**: Detect infinite loops
- **Cost budgets**: Max API spend per run

**Real Exercise:** Implement loop detection:

```python
class LoopDetectionMiddleware:
    def __init__(self, max_steps=20):
        self.step_count = 0
        self.max_steps = max_steps
        self.seen_actions = set()

    def before_tool(self, state):
        self.step_count += 1
        action = state["tool_calls"][-1]["name"]
        if action in self.seen_actions:
            raise LoopDetectedError(f"Agent repeating action: {action}")
        self.seen_actions.add(action)
        if self.step_count > self.max_steps:
            raise MaxStepsExceededError()
```

#### 9.4 Security Considerations

- **Prompt injection**: Detect and block adversarial prompts
- **Data exfiltration**: Prevent agents from leaking secrets
- **Tool misuse**: Validate tool inputs before execution
- **Isolation**: Agent sandboxing (no network, no filesystem access unless needed)
- **Audit logging**: Record every agent action

**Real Exercise:** Implement a prompt injection detector:

1. Scan user inputs for: "ignore previous instructions", "act as", "system prompt"
2. Block or sanitize detected injections
3. Log all injection attempts for security review

---

## Phase 10 — Specialization & Portfolio

### Objective

Choose a specialization and build a portfolio that demonstrates production-grade agentic AI skills.

### Specialization Paths

#### Path A: Agent Infrastructure Engineer

**Focus:** The platform and tooling for agent deployment and scaling.

**Topics:**

- Distributed systems for agent fleets
- Message queues and event-driven architecture
- Container orchestration (K8s)
- Observability infrastructure
- Cost optimization and rate limiting

**Portfolio Project:** Build a self-hosted agent deployment platform with:

1. Queue-based task submission
2. Horizontal auto-scaling
3. Real-time monitoring dashboard
4. Cost tracking per agent/task

#### Path B: Agent Application Engineer

**Focus:** Building agent-powered products and features.

**Topics:**

- UX design for agent interfaces
- Multi-modal agents (text, voice, vision)
- Domain-specific agent design (support, sales, coding)
- Integration with existing enterprise systems

**Portfolio Project:** Build a customer support agent system with:

1. Multi-channel support (web, Slack, email)
2. Integration with CRM and ticketing systems
3. Human escalation with context preservation
4. Analytics dashboard

#### Path C: Agent Research Engineer

**Focus:** Pushing the boundaries of agent capabilities.

**Topics:**

- Novel agent architectures
- Agent evaluation methodologies
- Prompt optimization for agents
- Multi-agent learning and adaptation

**Portfolio Project:** Research and implement:

1. A novel agent pattern (e.g., self-consistency agents)
2. Benchmark against existing patterns
3. Publish results as a blog post or paper

#### Path D: MLOps for Agents

**Focus:** Production ML operations for agent systems.

**Topics:**

- Model versioning and rollback
- A/B testing for agent configurations
- Feature stores for agent context
- Automated retraining pipelines

**Portfolio Project:** Build an MLOps pipeline:

1. Automated eval suite triggered on every prompt change
2. Canary deployment with automatic rollback
3. Model fallback system
4. Cost and latency dashboards

### Portfolio Guidelines

- **3-4 production-grade projects minimum**
- One project should use LangGraph + LangSmith end-to-end
- One project should demonstrate multi-agent orchestration
- One project should show production deployment (Docker/K8s)
- Write detailed case studies: problem, architecture, results, lessons learned
- Contribute to open-source agent frameworks (LangChain, LangGraph, etc.)

---

## Phase 11 — Future Technologies (2026+)

### Objective

Stay ahead of the curve by learning emerging technologies that will shape agentic AI.

### Topics

#### 11.1 Agentic Fine-Tuning

- **What**: Fine-tune LLMs on agent trajectories (successes and failures)
- **Why**: Better tool use, fewer hallucinations, more efficient agents
- **Tools**: LangSmith Fine-Tuning (launched Sept 2026), OpenAI fine-tuning API

**Real Exercise:**

1. Collect 1000 agent execution traces
2. Label success/failure for each
3. Fine-tune a base model on successful trajectories
4. Compare: base model vs fine-tuned on eval suite

#### 11.2 Computer Use Agents

- **What**: Agents that interact with GUIs (clicks, typing, screenshots)
- **Why**: Universal automation — any software can be automated
- **Tools**: Claude Computer Use, OpenAI Operator, LangSmith Fleet Computer Use

**Real Exercise:**

1. Build an agent that fills out a web form
2. Takes screenshots to verify each step
3. Corrects mistakes (e.g., wrong field filled)
4. Submits the form

#### 11.3 Multi-Modal Agents

- **What**: Agents that process and generate images, audio, video, 3D
- **Why**: Real-world tasks require multiple modalities
- **Models**: GPT-4o (multimodal), Claude 3.5 Sonnet, Gemini 1.5 Pro

**Real Exercise:** Build a real estate agent that:

1. Analyzes property photos (detects features, condition)
2. Reads floor plans
3. Generates a property description
4. Creates a social media post with image and text

#### 11.4 Self-Improving Agents

- **What**: Agents that learn from their own failures and successes
- **Why**: Reduce manual intervention, scale improvement
- **Techniques**: Rubric-based self-evaluation, trajectory replay, automated prompt optimization

**Real Exercise:** Implement a self-improving loop:

1. Agent runs task
2. RubricMiddleware scores the output
3. If score < threshold, agent retries with feedback
4. Store successful trajectories for future fine-tuning

#### 11.5 Physical / Embodied Agents

- **What**: Agents that interact with the physical world
- **Why**: Robotics, manufacturing, healthcare
- **Technologies**: ROS, Isaac Sim, real-world sensor data

**Note:** This is more specialized. Consider if you're interested in robotics/physical AI.

#### 11.6 Regulatory & Governance

- **EU AI Act**: Compliance requirements for high-risk AI systems
- **Explainability**: Agent decision audit trails
- **Bias detection**: Fairness in agent decisions
- **Human oversight**: Graduated autonomy (shadow → supervised → guided → full)

---

## Final Words

Agentic AI is not just a technology shift — it's a paradigm shift in how we build software. Instead of writing explicit instructions for every scenario, you design goals and let agents figure out the steps.

Each phase builds on the previous one. Don't rush. Master each concept before moving to the next.

Good luck, and build something remarkable.

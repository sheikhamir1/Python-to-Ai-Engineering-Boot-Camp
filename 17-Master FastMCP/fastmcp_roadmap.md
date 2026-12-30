# FastMCP 4.0.5 — Problem-Solved Learning Roadmap

> **Purpose:** This roadmap reorganizes the entire [FastMCP 4.0.5 documentation table of contents](https://gofastmcp.com/llms.txt) into **problem-based categories**. Each category starts with a real-world problem a developer faces, lists every relevant documentation topic, proposes a **mini-project** that solves that problem, and outlines the **tutorial** that will be delivered one-by-one next.
>
> **How to use this file:** Read it top-to-bottom as a learning path. When you approve a category, I will generate the full tutorial + working code (`.py` files with docstrings) for that mini-project before moving to the next.
>
> **LLM note:** Per your instruction, whenever a tutorial exercises LLM-driven features (generative UI, sampling, etc.), it will use **Google Gemini 1.5 Flash / 3.1 Flash** by default unless you specify otherwise.

---

## Legend — Roadmap Entry Format

Each category follows this structure:

| Field | Meaning |
|---|---|
| **Problem** | The real-world pain point this category solves. |
| **Why FastMCP** | What FastMCP provides that makes the solution practical. |
| **TOC Topics** | The documentation pages (v4.0.5) that map to this category. |
| **Key APIs** | The most important classes, decorators, and functions. |
| **Mini-Project** | A concrete, runnable application that demonstrates the category. |
| **Tutorial Will Cover** | What the step-by-step tutorial includes (server + client if applicable). |

---

## PART I — FOUNDATIONS: Getting Started & Core Concepts

FastMCP is a framework for the Model Context Protocol (MCP), a standard that lets LLM applications discover and call your tools, read your data, and run your prompts. These first categories lay the groundwork.

---

### Category 1 — Getting Started & Installation

**Problem:** *I've never used MCP before. How do I install FastMCP, launch a server, connect a client, and verify it works end-to-end?*

**Why FastMCP:** A single `FastMCP("name")` object holds your entire server. One decorator turns a Python function into an MCP tool. `mcp.run()` serves it over stdio, HTTP, or runs it in-process — no separate config files required.

**TOC Topics:**
- `getting-started/welcome` — Welcome & framework overview
- `getting-started/installation` — Install, verify, upgrade guides
- `getting-started/quickstart` — Build first server, call from client, add UI
- `getting-started/ai-assisted-development` — Give coding agents FastMCP docs
- `getting-started/whats-new` — What's new in FastMCP 4
- `deployment/running-server` — Running locally for development

**Key APIs:** `FastMCP`, `mcp.tool`, `mcp.run()`, `Client`, `fastmcp` CLI

**Mini-Project:** **"Hello MCP: The Echo Server"** — A server with a single `echo` tool and a `greeting` resource. A test client connects, lists components, calls the tool, reads the resource, and prints results.

**Tutorial Will Cover:**
- Installing FastMCP (`pip install fastmcp`)
- Creating a `FastMCP` server instance
- Registering a tool with `@mcp.tool` and a resource with `@mcp.resource`
- Running the server (`mcp.run()`, `fastmcp run`)
- Connecting with `Client(server)` (in-memory transport)
- Calling `list_tools`, `call_tool`, `read_resource`
- Verifying the full round-trip

---

### Category 2 — The Three Core Components: Tools, Resources, Prompts

**Problem:** *What are tools, resources, and prompts — the three pillar types in MCP — and how do I define each one in FastMCP?*

**Why FastMCP:** Each component type maps to a single decorator (`@mcp.tool`, `@mcp.resource`, `@mcp.prompt`). FastMCP auto-generates schemas from Python type annotations, handles async/sync execution, and supports docstrings (Google/NumPy/Sphinx) for descriptions.

**TOC Topics:**
- `servers/server` — FastMCP server class overview
- `servers/tools` — Tools: decorators, types, validation, annotations, ToolResult, error handling, timeouts
- `servers/resources` — Resources: URIs, templates, wildcard params, path security, ResourceResult
- `servers/prompts` — Prompts: templates, Message, PromptResult, argument types
- `servers/tool-fingerprinting` — Stable fingerprints for tool identity

**Key APIs:** `@mcp.tool`, `@mcp.resource`, `@mcp.prompt`, `ToolResult`, `Message`, `ResourceResult`, `PromptResult`, `Annotated`, `Field`, `ToolError`, `ResourceError`

**Mini-Project:** **"Personal Dashboard Server"** — A server exposing a calculator tool, a system-info resource (with templates for per-key lookups), and a prompt that generates analysis requests. Demonstrates return types (dict, dataclass, ToolResult), resource templates with path params, and multi-message prompts.

**Tutorial Will Cover (server):**
- Defining tools with type annotations, default values, `Annotated` descriptions, `Literal`/`Enum` constraints
- Return types: `str`, `int`, `dict`, dataclass, `ToolResult` with structured content + meta
- Error handling with `ToolError` and `mask_error_details`
- Timeouts (`timeout=` parameter) and `readOnlyHint` annotations
- Resources: static (`@mcp.resource("data://config")`), templates (`data://{key}`), wildcard paths
- Resource path security (`ResourceSecurity`, `exempt_params`)
- Prompts: single-message and multi-message (`Message`, `PromptResult`)
- Resource templates with query parameters (`{?format}`)

**Tutorial Will Cover (client):**
- `list_tools()`, `call_tool()` with structured content + `result.data`
- `list_resources()`, `read_resource(uri)`
- `list_prompts()`, `get_prompt(name, args)`

---

### Category 3 — Context, Logging & Progress

**Problem:** *My tools need to log progress, report how far along a long operation is, read other resources mid-execution, or request user input. How do I access MCP protocol features inside a function?*

**Why FastMCP:** The `Context` object (or `CurrentContext()` / `get_context()`) is injected as a parameter and exposes logging, progress, resource reads, elicitation, and request metadata — all automatically excluded from the MCP schema so clients never see them.

**TOC Topics:**
- `servers/context` — Context object: logging, progress, resource/prompt access, request state
- `servers/logging` — Server-side logging methods (`ctx.debug`, `ctx.info`, etc.)
- `servers/progress` — Progress reporting (`ctx.report_progress`)
- `servers/elicitation` — Server-initiated user input requests
- `servers/completions` — Argument completion (suggestions as the user types)

**Key APIs:** `Context`, `CurrentContext()`, `get_context()`, `ctx.report_progress()`, `ctx.info()/warning()/error()/debug()`, `ctx.read_resource()`, `ctx.list_resources()`, `ctx.elicit()`, `get_http_headers()`

**Mini-Project:** **"Progressive Data Pipeline"** — A tool that simulates a multi-step ETL process: reports progress at each stage, logs each step, reads a resource mid-run, and asks the user (via elicitation) for a final confirmation before committing.

**Tutorial Will Cover:**
- Injecting `Context` via type annotation and `CurrentContext()`
- Progress reporting: `ctx.report_progress(progress=50, total=100)`
- Logging levels: debug, info, warning, error
- Reading resources inside a tool: `ctx.read_resource(uri)`
- Listing prompts/resources: `ctx.list_resources()`, `ctx.list_prompts()`
- Request metadata: `ctx.request_id`, `ctx.client_id`, `ctx.transport`
- Argument completion handlers (`@mcp.completion`)

---

## PART II — SERVER ARCHITECTURE: Lifecycle, Composition & Transformation

As servers grow beyond a single file, you need lifecycle management, the ability to combine multiple servers, and ways to reshape what clients see.

---

### Category 4 — Server Lifecycle: Lifespans & Teardown

**Problem:** *I need to initialize a database connection, load ML models, or set up credentials when the server starts, and clean up when it stops. These should run once, not per request.*

**Why FastMCP:** The `@lifespan` decorator yields a context dict accessible in tools via `ctx.lifespan_context`. Lifespans compose with `|`, interoperate with FastAPI's lifespan via `combine_lifespans`, and run exactly once regardless of how many clients connect.

**TOC Topics:**
- `servers/lifespan` — Composable lifespans, context access, FastAPI interop
- `servers/testing` — Testing servers (uses in-memory client)
- `apps/development` — Local dev preview server (`fastmcp dev apps`)
- `servers/telemetry` — OpenTelemetry instrumentation
- `servers/storage-backends` — Persistent/distributed storage config

**Key APIs:** `@lifespan`, `lifespan_context`, `combine_lifespans`, `ContextManagerLifespan`

**Mini-Project:** **"Configured Analysis Server"** — A server whose lifespan opens a connection pool (simulated), loads a config file, and yields shared state. Tools read from the lifespan context. Includes a FastAPI integration example.

**Tutorial Will Cover:**
- Defining a lifespan with `@lifespan` + `try/finally` for cleanup
- Yielding a context dict and reading it in tools via `ctx.lifespan_context`
- Composing multiple lifespans with `|`
- Using `@asynccontextmanager` for backwards compatibility
- Integrating with FastAPI via `combine_lifespans`
- Testing lifespan setup/teardown

---

### Category 5 — Server Composition: Providers & Mounting

**Problem:** *My system has many focused servers (weather, calendar, database). How do I combine them into one server that clients connect to — and how do I source components from databases, files, or other MCP servers?*

**Why FastMCP:** A **provider** is a source of tools/resources/prompts. `LocalProvider` backs your decorators. `FastMCPProvider` wraps a mounted server. `ProxyProvider` connects to a remote server. `FilesystemProvider` discovers components from Python files. You can build custom providers for any data source.

**TOC Topics:**
- `servers/providers/overview` — Provider concept, built-in providers, composition
- `servers/providers/local` — Local provider (decorator-registered)
- `servers/providers/filesystem` — Auto-discovery from Python files
- `servers/providers/proxy` — Source from remote MCP servers
- `servers/providers/custom` — Build custom providers
- `servers/composition` — `mount()`, live composition, namespacing, conflict resolution
- `servers/skills` — Serve agent skills from a server (Skills extension)

**Key APIs:** `FastMCP("name", providers=[...])`, `mcp.mount(server)`, `mcp.add_provider()`, `create_proxy()`, `Provider` base class, `Skill`, `SkillCatalogProvider`

**Mini-Project:** **"Orchestrator Server"** — A main server that mounts a weather server, proxies a remote MCP (e.g., a filesystem MCP), loads tools from a local Python file, and serves a skill. Demonstrates `mount()`, `create_proxy()`, and multiple providers.

**Tutorial Will Cover (server):**
- Creating a `LocalProvider`-backed server with `@mcp.tool`
- Mounting a second FastMCP server with `mcp.mount(child, namespace="weather")`
- Proxying a remote HTTP MCP server with `create_proxy(url)`
- Using `FilesystemProvider` to discover components
- Building a custom provider
- Serving skills via `SkillCatalogProvider`

**Tutorial Will Cover (client):**
- Accessing namespaced tools (`weather_get_data`)
- Reading resources from mounted/proxied servers

---

### Category 6 — Component Transformation

**Problem:** *When I compose servers I get name conflicts. I have hundreds of tools and can't send them all to the LLM. I need to rename tools, expose resources-as-tools, or let an LLM write code that orchestrates my tools. How do I reshape the component surface?*

**Why FastMCP:** **Transforms** are a pipeline that modifies components as they flow from providers to clients. You add them with `mcp.add_transform()`. They compose, stack in order, and include built-in implementations for the most common reshaping tasks.

**TOC Topics:**
- `servers/transforms/transforms` — Transforms overview, mental model, custom transforms
- `servers/transforms/namespace` — Prefix names to avoid conflicts
- `servers/transforms/tool-transformation` — Rename, reshape arguments, customize behavior
- `servers/transforms/tool-search` — Replace large catalogs with search (regex/BM25/Jev)
- `servers/transforms/code-mode` — Let LLMs write Python to orchestrate tools in a sandbox
- `servers/transforms/resources-as-tools` — Expose resources to tool-only clients
- `servers/transforms/prompts-as-tools` — Expose prompts to tool-only clients
- `servers/visibility` — Control which components are available (enable/disable, tags, per-session)

**Key APIs:** `mcp.add_transform(Namespace("prefix"))`, `mcp.disable(names=..., tags=...)`, `mcp.enable(...)`, `RegexSearchTransform`, `BM25SearchTransform`, `ToolTransform`, `Transform` base class

**Mini-Project:** **"API Gateway Server"** — A server that namespaces three mounted sub-servers, applies a tool-search transform to its large catalog, renames a specific tool, and toggles visibility by tag (public vs admin).

**Tutorial Will Cover:**
- Applying `Namespace` to prevent conflicts
- Customizing tool names/descriptions with `ToolTransform`
- Adding regex and BM25 search transforms
- Enabling/disabling tools by name and tag
- Per-session visibility (`ctx.enable_components()`)
- Exposing resources-as-tools and prompts-as-tools
- Code mode for LLM-orchestrated tool execution

---

### Category 7 — Versioning & API Evolution

**Problem:** *I need to serve two different API versions (v1 and v2) from the same codebase. Clients should automatically get the highest version, but some clients need to pin to v1. How do I manage this?*

**Why FastMCP:** Components accept a `version` parameter. FastMCP tracks all versions per identifier, clients receive the highest by default, and `VersionFilter` lets you create distinct API surfaces from the same provider.

**TOC Topics:**
- `servers/versioning` — Versioned components, VersionFilter, version discovery, requesting specific versions
- `servers/transforms/version_filter` — (covered above)

**Key APIs:** `@mcp.tool(version="2.0")`, `VersionFilter(version_gte="2.0", version_lt="3.0")`, `VersionSpec`, `client.call_tool(..., version="1.0")`

**Mini-Project:** **"Versioned Calculator API"** — A calculator server with `calculate` tool at v1.0 (two args) and v2.0 (three args with a mode). Two separate server instances with different `VersionFilter` settings serve v1-only and v2-only clients. A client demonstrates requesting a specific version.

**Tutorial Will Cover:**
- Registering multiple versions of the same tool/resource/prompt
- Creating `VersionFilter` transforms to expose specific version ranges
- Client-side version selection (`call_tool(..., version="1.0")`)
- Version discovery via `tool.meta.fastmcp.versions`
- Removing specific versions
- Migration workflow

---

## PART III — PRODUCTION: Security, Deployment & Performance

These categories cover taking a FastMCP server from a demo to production-grade: authentication, hosting, scaling, observability, and hardening.

---

### Category 8 — Authentication & Authorization

**Problem:** *My server runs over HTTP and is accessible on the network. I need to verify who is calling (API keys, OAuth, JWTs) and control what authenticated users can access. How do I do this the MCP way?*

**Why FastMCP:** FastMCP provides `AuthProvider` subclasses for every common scenario: simple bearer tokens, full OAuth 2.1 with external providers (GitHub, Google, Auth0, etc.), self-hosted OAuth, and machine-to-machine. It also handles per-provider OAuth proxy flows, identity assertion, and multi-source auth composition.

**TOC Topics:**
- `servers/auth/authentication` — Auth overview, responsibility levels, provider types
- `server/auth/token-verification` — JWT/bearer token validation
- `servers/auth/remote-oauth` — DCR-based providers (Descope, WorkOS, Auth0)
- `servers/auth/oauth-proxy` — Bridge non-DCR providers (GitHub, Google, Azure)
- `servers/auth/oidc-proxy` — OIDC identity providers
- `servers/auth/full-oauth-server` — Self-contained OAuth server
- `servers/auth/multi-auth` — Accept tokens from multiple sources
- `server/auth/identity-assertion` — Enterprise identity assertion (SEP-990)
- `servers/authorization` — Callable-based authorization checks
- `integrations/auth0`, `integrations/google`, `integrations/github`, `integrations/azure`, `integrations/descope`, `integrations/workos`, `integrations/keycloak`, `integrations/cognito`, `integrations/supabase`, `integrations/propelauth`, `integrations/scalekit`, `integrations/huggingface` — Provider-specific guides

**Key APIs:** `JWTVerifier`, `AuthKitProvider`, `GitHubProvider`, `GoogleProvider`, `OAuthProxy`, `MultiAuth`, `IdentityAssertion`, `require_roles`, `FastMCP("name", auth=...)`

**Mini-Project:** **"Secure Notes API"** — A notes server protected by OAuth (Google), with per-user authorization. Demonstrates token verification, role-based access control, and a public vs private tool split using `MultiAuth`.

**Tutorial Will Cover:**
- Configuring a `TokenVerifier` for JWT validation
- Setting up `OAuthProxy` with GitHub (DCR bridge)
- Full OAuth server for self-hosted auth
- Composing multiple auth sources with `MultiAuth`
- Authorization checks (`require_roles`, callable-based)
- Client authentication (Bearer, OAuth, client-credentials, CIMD)
- Identity assertion for agent-to-server flows

---

### Category 9 — HTTP Deployment & Production Hosting

**Problem:** *I need to deploy my server over HTTP so remote clients can connect, scale it behind a load balancer, protect against DNS rebinding, handle long-running SSE streams, and monitor its health. How?*

**Why FastMCP:** `mcp.run(transport="http")` or `mcp.http_app()` creates an ASGI app compatible with any ASGI server. FastMCP handles OAuth well-known routes, SSE buffering, host/origin protection, gateway routing headers, and provides hooks for health checks and custom middleware.

**TOC Topics:**
- `deployment/http` — HTTP deployment, ASGI apps, nginx, scaling, CORS, health checks
- `deployment/sandboxed-agents` — Expose tools to isolated agents without long-lived creds
- `deployment/prefect-horizon` — Enterprise MCP platform
- `deployment/server-configuration` — `fastmcp.json` project config

**Key APIs:** `mcp.http_app()`, `mcp.run(transport="http")`, `@mcp.custom_route("/health")`, `host_origin_protection`, `EventStore`, `StreamableHttpTransport`, `cache_ttl`, `stateless_http`

**Mini-Project:** **"Production Notes Server"** — A complete deployment: ASGI app behind Uvicorn, nginx config with SSE support, health check endpoint, host/origin protection, CORS for browser clients, and a systemd service file. Demonstrates stateless mode for horizontal scaling.

**Tutorial Will Cover:**
- Choosing direct HTTP server vs ASGI app
- Custom path, health checks, custom middleware
- Host and origin protection (DNS rebinding defense)
- SSE polling for long-running operations (`EventStore`, `close_sse_stream()`)
- Gateway routing headers (`Mcp-Method`, `Mcp-Name`, `x-mcp-header`)
- Stateless HTTP mode for horizontal scaling
- nginx config with proper SSE buffering settings
- CORS configuration for browser-based MCP clients
- Environment variable configuration for secrets
- OAuth token security (JWT signing keys, persistent storage)

---

### Category 10 — Middleware, Caching & Observability

**Problem:** *I need to add cross-cutting behavior — logging every request, rate-limiting abusive clients, caching expensive results, handling errors consistently, and measuring performance — without touching every tool.*

**Why FastMCP:** Middleware is a pipeline that wraps every MCP message. FastMCP ships built-in middleware for logging, timing, rate limiting, error handling, response caching, response limiting, and ping/keepalive. You can also write custom middleware to intercept and transform any message.

**TOC Topics:**
- `servers/middleware` — Middleware framework, hooks, execution order, custom middleware
- `server/middleware-logging` — Logging middleware
- `server/middleware-timing` — Timing middleware
- `server/middleware-rate-limiting` — Rate limiting (token bucket, sliding window)
- `server/middleware-error-handling` — Error handling and retries
- `server/middleware-caching` — Response caching with storage backends
- `server/middleware-response-limiting` — Truncate large responses
- `server/middleware-ping` — Keepalive pings
- `server/middleware-dereference` — Schema dereferencing
- `server/middleware-tool-injection` — Tool injection
- `server/middleware-authorization` — Authorization middleware
- `servers/telemetry` — OpenTelemetry tracing

**Key APIs:** `Middleware` base class, `on_message`/`on_request`/`on_notification`/`on_call_tool` hooks, `MiddlewareContext`, `ErrorHandlingMiddleware`, `RateLimitingMiddleware`, `ResponseCachingMiddleware`, `LoggingMiddleware`, `TimingMiddleware`

**Mini-Project:** **"Observability-Ready Server"** — A server with a logging + timing + rate-limiting + error-handling middleware stack, plus response caching for slow tools. Demonstrates custom middleware for audit logging.

**Tutorial Will Cover:**
- Adding built-in middleware (logging, timing, rate limiting, error handling)
- Custom middleware: `on_call_tool`, `on_list_tools`, `on_request` hooks
- Modifying requests and responses in middleware
- Denying requests with `ToolError`/`McpError`
- Response caching with custom storage backends (Redis)
- Response limiting for large outputs
- OpenTelemetry integration
- Audit logging middleware pattern

---

## PART IV — INTERACTIVITY: Engaging Users & Agents

These categories cover making your tools conversational and asynchronous — letting them ask questions, run in the background, and maintain state across calls.

---

### Category 11 — Background Tasks & Asynchronous Execution

**Problem:** *My tool takes minutes to run. I can't keep an HTTP connection open, and I need progress updates. Clients should start the task, poll for status, and get the result when done — even across server restarts.*

**Why FastMCP:** The `fastmcp-tasks` package implements the MCP tasks extension (`io.modelcontextprotocol/tasks`) on top of [Docket](https://github.com/chrisguidry/docket). Add `task=True` to a tool and `TasksExtension()` to the server; the client transparently handles the task handle and polling cycle.

**TOC Topics:**
- `servers/tasks` — Task extension, execution modes, backends (memory/Redis), workers, mid-task input
- `server/dependencies` — Docket dependencies (`CurrentDocket`, `CurrentWorker`, `Progress`)

**Key APIs:** `@mcp.tool(task=True)`, `TaskConfig(mode="optional"|"required"|"forbidden")`, `TasksExtension(url="redis://...")`, `Progress`, `CurrentDocket()`, `CurrentWorker()`

**Mini-Project:** **"Batch Processing Server"** — A server with a long-running image-processing task that reports progress, can ask for input mid-task (guard pattern), survives restarts via Redis backend, and runs across multiple worker processes.

**Tutorial Will Cover:**
- Enabling the TasksExtension (`pip install "fastmcp[tasks]"`)
- Marking tools as task-capable (`task=True`, `TaskConfig`)
- Progress reporting (`Progress` dependency)
- In-memory backend for development, Redis for production
- Horizontal scaling with separate workers (`worker_cli worker server.py`)
- Mid-task elicitation (guard pattern with `InputRequiredResult`)
- Credentials-at-rest encryption (`FASTMCP_TASKS_ENCRYPTION_KEY`)
- Rotating Redis credentials (`CredentialProvider`)

---

### Category 12 — User Elicitation & the Guard Pattern

**Problem:** *My tool needs information it doesn't have upfront — user preferences, missing parameters, or confirmation before a destructive action. On the modern stateless MCP protocol, tools can't push requests mid-execution. How do I ask the user?*

**Why FastMCP:** FastMCP provides **two** elicitation patterns depending on protocol era. On handshake connections, `ctx.elicit()` pushes a request synchronously. On modern `2026-07-28` connections, the tool **returns** an `InputRequiredResult` describing what it needs — the client answers, re-issues the call, and the tool reads `ctx.input_responses` on the next round.

**TOC Topics:**
- `servers/elicitation` — Elicitation overview, `ctx.elicit()`, guard pattern, `InputRequiredResult`, multi-round flow, state sealing
- `servers/sampling` — LLM text generation (direct call or ask-the-caller), removed methods in v4
- `server/auth/identity-assertion` — Identity assertion (related enterprise identity)
- `server/extensions` — Server extensions (tasks extension example)

**Key APIs:** `ctx.elicit()`, `InputRequiredResult`, `ElicitRequest`/`ElicitRequestFormParams`, `ctx.input_responses`, `ctx.request_state`, `RequestStateSecurity`, `CreateMessageRequest`, `SamplingMessage`

**Mini-Project:** **"Interactive Booking Assistant"** — A flight-booking tool that asks for destination → date → confirmation across multiple rounds using the guard pattern. Includes `request_state` sealing for load-balanced deployments and a `fastmcp.Client` with an elicitation handler.

**Tutorial Will Cover:**
- `ctx.elicit()` on handshake-era connections (scalar types, enums, Literals, multi-select, structured responses, default values)
- The guard pattern: returning `InputRequiredResult` with `ElicitRequest`
- Reading answers from `ctx.input_responses`
- Carrying state across rounds with `ctx.request_state` + `RequestStateSecurity`
- Driving the loop from a client with an elicitation handler
- Protocol branching (`ctx.request_context.protocol_version`)
- Sampling: calling an LLM directly (Gemini/Anthropic) vs asking the caller's model

---

### Category 13 — Session & Request State

**Problem:** *The modern MCP protocol is stateless — each request is independent. How do I persist a shopping cart, user preferences, or conversation history across requests? And how do I store per-request data (like a DB connection a middleware opened) that a tool handler can access?*

**Why FastMCP:** FastMCP provides two distinct state mechanisms: **request state** (`ctx.set_state`/`ctx.get_state`) for intra-request data shared between middleware and handlers, and **session state** (`UserSession` / `SessionId`) for data that persists across requests, scoped to the authenticated user and isolated between users.

**TOC Topics:**
- `servers/sessions` — Session state: `UserSession`, `SessionId`, `SessionProvider`, isolation, storage
- `servers/context` — Request state (`ctx.set_state`, `ctx.get_state`, `ctx.delete_state`)
- `servers/storage-backends` — Configuring persistent/distributed storage

**Key APIs:** `UserSession`, `SessionId`, `SessionProvider`, `mcp.add_provider(SessionProvider())`, `get_session()`, `session.get/set/delete/clear`, `ctx.set_state/get_state`, `session_state_store`, `TTLClampWrapper`

**Mini-Project:** **"Stateful Assistant"** — A server with a per-user memory (name, preferences) using `UserSession`, and a shopping-cart tool using `SessionId` with `create_session`/`end_session`. Demonstrates Redis-backed session storage and cross-replica isolation.

**Tutorial Will Cover:**
- `UserSession` for per-user state (requires auth)
- `SessionId` + `SessionProvider` for user-managed sessions
- `create_session`/`end_session` lifecycle
- Isolation model: user-keyed + session-keyed
- Configuring a shared `session_state_store` (Redis with TTL clamp)
- Request state: `ctx.set_state`/`ctx.get_state` for middleware→handler communication
- Non-serializable state (`serializable=False`)

---

## PART V — USER INTERFACES: Interactive & Generative Apps

FastMCP Apps let your tools return interactive UIs — forms, charts, dashboards — rendered directly in the conversation.

---

### Category 14 — Interactive Apps with Prefab UI

**Problem:** *My tools return raw JSON that's hard to read. I want to show the LLM and user a nice table, chart, or dashboard with interactive filtering, sorting, and forms — all rendered in their conversation.*

**Why FastMCP:** FastMCP integrates with [Prefab](https://prefab.prefect.io) — a React UI library that renders in a sandboxed iframe. Return a Prefab component (or `PrefabApp`) from a tool with `app=True`, and the host renders it. Prefab has 100+ components (DataTable, BarChart, forms, cards) and a reactive state system.

**TOC Topics:**
- `apps/overview` — Apps concept, architecture
- `apps/quickstart` — Build first app in under a minute
- `apps/prefab` — Interactive Tools: Prefab components, charts, tables, reactive state, CSP
- `apps/fastmcp-app` — FastMCPApp: entry points vs backend tools, `CallTool`, forms, state, composition safety
- `apps/development` — Local dev preview (`fastmcp dev apps`)
- `apps/examples` — Sales dashboard, system monitor, quiz, map
- `apps/architecture` — Pipeline: Python → JSON tree → structuredContent → renderer iframe → host UI

**Key APIs:** `@mcp.tool(app=True)`, `FastMCPApp("name")`, `@app.ui()` / `@app.tool()`, `CallTool(fn_name)`, `SetState`, `ShowToast`, `Form.from_model()`, `PrefabApp`, Prefab components (`DataTable`, `BarChart`, `Column`, `Row`, `Metric`, `Badge`)

**Mini-Project:** **"Team Directory App"** — A `FastMCPApp` with a searchable employee directory. The model sees a `team_directory` entry point; the UI shows a DataTable with search, a bar chart of departments, and a form to add employees. Backend tools are hidden from the model. Demonstrates `FastMCPApp` composition safety and `CallTool` with function references.

**Tutorial Will Cover:**
- Declaring `FastMCPApp` with entry points (`@app.ui()`) and backend tools (`@app.tool()`)
- Building UIs with Prefab components (DataTable, BarChart, Metric, Badge, Column, Row)
- Reactive client-side state (`state`, `Rx`, `If`, `Select`, `Switch`)
- `CallTool` with function references (composition-safe, survives namespacing)
- Forms: manual (`Input`, `Select`, `Textarea`) and Pydantic-generated (`Form.from_model`)
- `on_success`/`on_error` callbacks with `SetState`/`ShowToast`
- Loading states with reactive `Rx`
- CSP configuration for external resources
- `fastmcp dev apps` for local preview
- Returning `ToolResult` with a text summary for the LLM alongside the UI

---

### Category 15 — Generative UI & Custom HTML

**Problem:** *I want the LLM to design arbitrary UIs at runtime (Generative UI), or I need a UI that Prefab can't build (maps, 3D, my own React app). How do I go beyond the prefab components?*

**Why FastMCP:** **Generative UI** lets the LLM write and execute Prefab Python code in a Pyodide sandbox — the UI streams in as it's generated. **Custom HTML apps** give you full control: write your own HTML/CSS/JS, communicate with the host via the `@modelcontextprotocol/ext-apps` SDK's `AppBridge`, and load it as a `ui://` resource.

**TOC Topics:**
- `apps/generative` — Generative UI: `GenerativeUI`, Pyodide sandbox, streaming renderer, component search
- `apps/low-level` — Custom HTML: `AppConfig`, `ui://` resources, `postMessage` protocol, sandbox permissions
- `apps/providers/approval` — Approval gates
- `apps/providers/choice` — Clickable option selection
- `apps/providers/file-upload` — Drag-and-drop file upload
- `apps/providers/form` — (covered in Category 14)

**Key APIs:** `GenerativeUI()`, `AppConfig(resource_uri=...)`, `@mcp.resource("ui://...")`, `App` class from `@modelcontextprotocol/ext-apps`, `ResourceCSP`, `ResourcePermissions`

**Mini-Project:** **"Dynamic Report Studio"** — An app where the LLM writes a custom dashboard (Generative UI) based on a natural-language request ("sales dashboard with bar chart and summary cards"). Plus a custom HTML page for an interactive map component.

**Tutorial Will Cover:**
- Setting up `GenerativeUI()` with the LLM (Gemini 1.5 Flash)
- Streaming renderer and `search_prefab_components`
- Passing data to the LLM's generated code
- Pyodide sandbox limitations and requirements (Deno for server-side validation)
- Custom HTML apps: `AppConfig`, `ui://` resources, `AppBridge`
- `postMessage` communication between iframe and host
- Sandbox permissions, CSP, and domain configuration
- Prefab extension points where custom HTML bridges gaps

---

### Category 16 — Ready-Made UI Providers (Approval, Choice, File Upload)

**Problem:** *I need common interactive patterns — human approval gates, choice buttons, drag-and-drop file uploads, structured form input — but I don't want to build each from scratch. How do I add these with minimal code?*

**Why FastMCP:** FastMCP ships provider classes for the most common UI patterns. Each registers two tools: a model-visible entry point that opens the UI, and an app-only backend tool that processes the submission.

**TOC Topics:**
- `apps/providers/approval` — Approval gates
- `apps/providers/choice` — Clickable options
- `apps/providers/file-upload` — Drag-and-drop upload
- `apps/providers/form` — Pydantic model forms (also covered in Category 14)

**Key APIs:** `Approval()`, `Choice()`, `FileUpload()`, `FormInput(model=...)`, `mcp.add_provider(...)`

**Mini-Project:** **"Multi-Step Workflow App"** — A deployment assistant app that chains four UI providers: (1) Choice for selecting an environment, (2) FileUpload for uploading a config, (3) Approval before deploying, (4) FormInput for a bug report.

**Tutorial Will Cover:**
- `Approval` provider: human-in-the-loop confirmation before destructive actions
- `Choice` provider: clickable option selection vs free text
- `FileUpload` provider: drag-and-drop, MIME type validation
- `FormInput` provider: Pydantic model → validated form, `on_submit` callback, `send_message`
- How the entry-point/backend-tool split works
- Configuring each provider's options (titles, button labels, tool names)

---

## PART VI — CLIENT DEVELOPMENT & INTEGRATION

These categories cover programmatically connecting to servers, integrating with AI ecosystems, and developer tooling.

---

### Category 17 — Client API, Transports & Groups

**Problem:** *I need to connect to MCP servers from Python — local subprocesses, remote HTTP, in-memory for testing, or multiple servers at once. How do I configure transports, handle notifications, and manage sessions?*

**Why FastMCP:** The `fastmcp.Client` class auto-selects the transport from what you pass (`FastMCP` instance → in-memory, `Path` → stdio, `str` URL → HTTP). It supports protocol negotiation (`mode="auto"/"legacy"`), caching, callback handlers, and `ClientGroup` for multi-server aggregation with collision-checked namespacing.

**TOC Topics:**
- `clients/client` — Client overview, use cases, connection lifecycle, protocol negotiation
- `clients/client-only-package` — Using client without full server
- `clients/transports` — STDIO, HTTP, SSE, in-memory, multi-server config
- `clients/client-groups` — Multiple independent servers under one catalog
- `clients/fastmcp-remote` — Bridge remote servers into stdio-only hosts
- `clients/tools` — Calling tools, result formats, error handling, version selection
- `clients/resources` — Reading static and templated resources
- `clients/prompts` — Retrieving rendered prompt templates
- `clients/notifications` — Handling `list_changed` notifications
- `clients/roots` — Providing local paths to servers
- `clients/progress` — Progress monitoring
- `clients/logging` — Receiving server log messages
- `clients/sampling` — Answering server LLM requests (client-side)
- `clients/elicitation` — Handling server input requests (client-side)
- `clients/tasks` — Calling long-running tools without blocking
- `clients/auth/oauth` — Client OAuth
- `clients/auth/client-credentials` — Machine-to-machine
- `clients/auth/cimd` — Client ID Metadata Documents
- `clients/auth/bearer` — Bearer token

**Key APIs:** `Client(server_or_url)`, `Client(config)`, `mode="auto"`, `ClientGroup(...)`, `StdioTransport`, `StreamableHttpTransport`, `SSETransport`, `client.call_tool()`, `client.read_resource()`, `client.get_prompt()`, callback handlers

**Mini-Project:** **"Multi-Server Agent Runner"** — A Python script that connects to three servers (in-memory test, local stdio subprocess, remote HTTP), uses `ClientGroup` to unify them, calls tools across all three, handles notifications and progress, and caches listings.

**Tutorial Will Cover:**
- Creating clients: in-memory, stdio (with env vars), HTTP (with headers), SSE
- Protocol negotiation: `mode="auto"`, `mode="legacy"`, pinned versions
- `ClientGroup` for multi-server aggregation with `{server}_{tool}` namespacing
- `call_tool` with structured results (`result.data`, `result.content`)
- `read_resource` and `read_resource` with templates
- `get_prompt` with argument serialization
- Callback handlers: `log_handler`, `progress_handler`, `sampling_handler`, `elicitation_handler`
- Notifications and roots
- `fastmcp-remote` (CLI and programmatic)
- Client authentication: Bearer, OAuth, client-credentials, CIMD
- Response caching (`cache=True`, `CacheConfig`, shared Redis store)
- Per-server timeouts in multi-server configs

---

### Category 18 — AI SDK & Agent Integration

**Problem:** *I want to connect my FastMCP server to GPT, Claude, Gemini, or a Pydantic AI agent. I also want to install my server into Claude Desktop, Cursor, or the Gemini CLI. How do I bridge FastMCP with the AI ecosystem?*

**Why FastMCP:** FastMCP provides integration guides for every major LLM SDK and agent client. For AI SDKs (OpenAI, Anthropic, Gemini, Pydantic AI), the pattern is: list server tools → adapt schemas to the SDK's tool format → when the model requests a call, invoke `call_tool()` and return the result. For agent clients (Claude Desktop, Cursor, Gemini CLI), FastMCP's CLI generates the `mcp.json` config automatically.

**TOC Topics:**
- `integrations/fastapi` — FastAPI + FastMCP
- `integrations/openapi` — Generate MCP servers from OpenAPI specs
- `integrations/chatgpt` — ChatGPT integration
- `integrations/claude-code` — Claude Code
- `integrations/claude-desktop` — Claude Desktop
- `integrations/cursor` — Cursor
- `integrations/gemini-cli` — Gemini CLI
- `integrations/goose` — Goose
- `integrations/anthropic` — Anthropic API
- `integrations/gemini` — Gemini SDK
- `integrations/openai` — OpenAI API
- `integrations/pydantic-ai` — Pydantic AI with MCPToolset
- `integrations/mcp-json-configuration` — Generate mcp.json for any client

**Key APIs:** `MCPToolset` (Pydantic AI), `Client` integration patterns, `fastmcp install` CLI commands, `fastmcp mcp-json` config generation

**Mini-Project:** **"Gemini-Agent with MCP Tools"** — A Pydantic AI agent (using Gemini 1.5 Flash) that connects to a FastMCP weather server and a notes server, can call their tools in conversation, and is also installable into the Gemini CLI.

**Tutorial Will Cover:**
- Adapting FastMCP tools to OpenAI function-call format
- Using Anthropic's `MCPToolset` with Claude
- Building a Pydantic AI agent with `MCPToolset` (Gemini model)
- Using `fastmcp install cursor` to install into Cursor
- Using `fastmcp install gemini-cli` for Gemini CLI
- Using `fastmcp install claude-desktop` for Claude Desktop
- Generating `mcp.json` for any client
- Wrapping an OpenAPI spec as an MCP server
- Mounting FastMCP in a FastAPI app

---

### Category 19 — CLI, Testing & Project Configuration

**Problem:** *How do I inspect a server's components, install it into various clients, generate a typed CLI from it, test it with pytest, and configure my project declaratively?*

**Why FastMCP:** The `fastmcp` CLI provides commands for running, inspecting, installing, and generating. Testing uses `pytest-asyncio` + the in-memory `Client`. `fastmcp.json` gives portable project-level config.

**TOC Topics:**
- `cli/overview` — CLI commands
- `cli/running` — Run, develop, configure servers
- `cli/install-mcp` — Install for Claude, Cursor, Gemini, etc.
- `cli/inspecting` — View a server's tools/resources/prompts
- `cli/client` — List tools, call from CLI
- `cli/generate-cli` — Scaffold typed CLI from any server
- `cli/auth` — CIMD documents
- `more/settings` — Environment variables & .env
- `more/faq` — Frequently asked questions
- `servers/testing` — pytest testing patterns

**Key APIs:** `fastmcp run`, `fastmcp dev`, `fastmcp inspect`, `fastmcp install`, `fastmcp list`, `fastmcp call`, `fastmcp generate cli`, `Client(server)` for tests

**Mini-Project:** **"CLI-Ready Todo Server"** — A todo server fully instrumented for development: `fastmcp inspect` to verify components, `fastmcp run` for serving, `fastmcp generate cli` for a typed CLI, pytest test suite, and `fastmcp.json` config.

**Tutorial Will Cover:**
- Installing and running servers via CLI (`fastmcp run server.py`)
- Inspecting servers (`fastmcp inspect`)
- Listing/calling tools from CLI (`fastmcp list`, `fastmcp call`)
- Installing into clients (`fastmcp install cursor`, `fastmcp install gemini-cli`)
- Generating a typed CLI (`fastmcp generate cli`)
- Testing with pytest + `Client(server)` fixtures
- `fastmcp.json` project configuration
- Settings and environment variables

---

## PART VII — MIGRATION & EXTRAS

---

### Category 20 — Migration & Upgrade Guides

**Problem:** *I have existing MCP servers built on FastMCP 2.x, FastMCP 3.x, or the bare MCP Python SDK. How do I migrate to FastMCP 4?*

**Why FastMCP:** FastMCP 4 introduced protocol negotiation (both eras from one server), removed `ctx.sample()`/`ctx.sample_step()`, introduced session state, and upgraded to MCP Python SDK v2. The upgrade guides walk through each migration path.

**TOC Topics:**
- `getting-started/upgrading/from-fastmcp-3` — Upgrade notes (v4 changes)
- `getting-started/upgrading/from-fastmcp-2` — FastMCP 2 → 3
- `getting-started/upgrading/from-mcp-sdk-v1` — MCP SDK v1 → FastMCP
- `getting-started/upgrading/from-mcp-sdk-v2` — MCP SDK v2 → FastMCP
- `getting-started/upgrading/from-low-level-sdk-v1` — Low-level SDK v1
- `getting-started/upgrading/from-low-level-sdk-v2` — Low-level SDK v2

**Mini-Project:** *(No new code — migration exercise)* — Walk through upgrading a real FastMCP 3 server to FastMCP 4, noting breaking changes and new recommended patterns.

**Tutorial Will Cover:**
- Breaking changes in FastMCP 4 (protocol negotiation, removed methods, new APIs)
- Migrating from FastMCP 3: `ctx.sample()` → direct LLM call or guard pattern
- Migrating from FastMCP 2: decorator/API changes
- Migrating from raw MCP SDK: adopting the FastMCP high-level API
- Testing the migrated server

---

## Suggested Learning Order

```
Part I  Foundations
  1 → 2 → 3

Part II Server Architecture
  4 → 5 → 6 → 7

Part III Production
  8 → 9 → 10

Part IV Interactivity
  11 → 12 → 13

Part V User Interfaces
  14 → 15 → 16

Part VI Client & Integration
  17 → 18 → 19

Part VII Migration
  20
```

**Cross-cutting topics** referenced across categories:
- `server/auth/*` pages — Identity providers detailed in Category 8
- `integrations/*` pages — Covered in Category 18
- `more/settings` — Referenced in Categories 9, 19
- `more/faq` — Referenced in Category 19
- `development/*` — Contributing/testing internals (supplementary)
- `python-sdk/*` — API reference (supplementary, linked from each category)

---

## Notes

- **Gemini usage:** Tutorials that involve LLM generation (Categories 12, 15, 18) will use **Gemini 1.5 Flash** by default. If you prefer Gemini 3.1 Flash or another model, tell me.
- **FastAPI:** No restrictions — Categories 4, 9, 18 include FastAPI integration where relevant.
- **File structure:** Each tutorial's code will be written as a self-contained `.py` file with docstrings explaining every concept, runnable with `fastmcp run`.
- **Version:** All content targets **FastMCP 4.0.5** (current `main`/latest stable).

---

## Consistency Rules

These rules govern every tutorial file written for this project:

1. **Folder layout:** Each category gets its own folder `cat{N}_{slug}/` (e.g. `cat1_getting_started/`). Server and client files live inside.
2. **File naming:** `category{N}_{short_name}.{role}.py` (e.g. `category1_echo_server.py`, `category1_client.py`).
2. **Docstrings:** Use **Google-style** docstrings on every function/class. Each docstring must explain *why* (the MCP concept), not just *what* the code does.
3. **Comments:** Only use inline comments when explaining MCP-specific behavior (transport selection, auto-generated schema, etc.). Avoid trivial restatements of code.
4. **In-memory testing:** Every server tutorial must include or be testable via a client script using `Client(server)` in-memory transport (no network needed).
5. **Gemini env:** Read `GEMINI_API_KEY` and `GEMINI_MODEL` from `.env` (via `python-dotenv`, already installed). Never hard-code the API key in source.
6. **Entry point:** Server files must end with `if __name__ == "__main__": mcp.run()`.
7. **No external commits:** Do not run `git commit` unless explicitly asked.
8. **One concept per file:** Keep each `.py` file focused on demonstrating the category's problem. Split into server + client where both exist.
9. **Inspector:** For manual testing use `fastmcp dev inspector <server.py>`; for UI apps (Cat 14-16) use `fastmcp dev apps <server.py>` to render Prefab UIs. These are manual tools; `client.py` remains the automated smoke test.

---

*Approve this roadmap to begin receiving tutorials. You can request changes to any category — reorder, merge, split, or remove — before I start implementing.*

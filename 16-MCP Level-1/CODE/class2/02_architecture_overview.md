# Phase 0.2 — Architecture Overview

> Protocol version: 2026-07-28

---

## 1. Scope of MCP

MCP is not just a spec — it's a small ecosystem of projects:

1. **MCP Specification** — the authoritative protocol requirements (JSON-RPC based).
2. **MCP SDKs** — language-specific implementations (Python, TypeScript, Java, Kotlin, C#, Ruby, etc.).
3. **MCP Development Tools** — e.g. the MCP Inspector (testing/debugging).
4. **MCP Reference Server Implementations** — example servers (filesystem, etc.).

> MCP focuses **solely on the protocol for context exchange**. It does NOT dictate how AI apps use LLMs or manage context.

### Visual: MCP ecosystem

```mermaid
flowchart TB
    Spec[MCP Specification] --> SDKs[MCP SDKs<br/>Python/TS/Java/...]
    Spec --> Tools[MCP Dev Tools<br/>Inspector]
    Spec --> Ref[MCP Reference Servers]
    SDKs --> Impl[Your Implementation]
    Tools --> Impl
    Ref --> Impl
```

---

## 2. Participants (3 roles)

MCP follows a **client-server architecture** where an **MCP host** (an AI app like Claude Code / Claude Desktop / VS Code) establishes connections to one or more MCP servers. The host creates **one MCP client per server**, and each client maintains a dedicated connection to its server.

| Participant    | Role                                                                                                 |
| -------------- | ---------------------------------------------------------------------------------------------------- |
| **MCP Host**   | The AI application that coordinates & manages multiple MCP clients (UI, consent, LLM integration).   |
| **MCP Client** | A component that maintains a connection to ONE server and obtains context from it for the host.      |
| **MCP Server** | A program that provides context to clients (tools, resources, prompts). Can run locally or remotely. |

**Example:** VS Code is a host. Connecting to the Sentry server → VS Code runtime creates Client 1 → Server A (Sentry, remote). Connecting to the filesystem server → creates Client 2 → Server B (local).

**Server location:**

- **Local MCP server** — runs on the same machine, uses **STDIO** transport (e.g. filesystem server launched by Claude Desktop).
- **Remote MCP server** — runs on a platform, uses **Streamable HTTP** transport (e.g. Sentry server).

### Visual: host with multiple clients

```mermaid
graph TB
    subgraph Host["MCP Host (AI Application)"]
        C1[MCP Client 1]
        C2[MCP Client 2]
        C3[MCP Client 3]
        C4[MCP Client 4]
    end
    SA["MCP Server A - Local<br/>(Filesystem)"]
    SB["MCP Server B - Local<br/>(Database)"]
    SC["MCP Server C - Remote<br/>(Sentry)"]
    C1 ---|"Dedicated connection"| SA
    C2 ---|"Dedicated connection"| SB
    C3 ---|"Dedicated connection"| SC
    C4 ---|"Dedicated connection"| SC
```

Note: a remote server typically serves MANY clients; a local stdio server typically serves ONE client.

---

## 3. Two layers

### 3.1 Data layer (inner)

Defines the JSON-RPC 2.0 based exchange protocol: message structure & semantics. Includes:

- **Discovery** — client queries server's supported protocol versions, capabilities, identity via `server/discover`.
- **Server features** — tools (AI actions), resources (context data), prompts (interaction templates).
- **Client features** — servers can elicit input from the user. (Sampling is **deprecated** as of 2026-07-28.)
- **Utility features** — notifications (real-time updates), progress tracking (long-running ops).

### 3.2 Transport layer (outer)

Manages communication channels & auth between clients and servers: connection establishment, message framing, secure communication.

Two transport mechanisms:

1. **Stdio transport** — standard input/output streams; direct process communication on the same machine; optimal performance, no network overhead. (Local servers.)
2. **Streamable HTTP transport** — HTTP POST for client→server messages + optional SSE for streaming. Enables remote communication. Supports standard HTTP auth (bearer tokens, API keys, custom headers). MCP recommends **OAuth** for obtaining tokens.

The transport layer abstracts communication details from the protocol layer, so the same JSON-RPC 2.0 messages work over any transport.

### Visual: two layers (onion)

```mermaid
flowchart TB
    subgraph Outer["Transport Layer (outer)"]
        T1[stdio]
        T2[Streamable HTTP + SSE]
        Auth[Auth: OAuth / tokens]
    end
    subgraph Inner["Data Layer (inner)"]
        JSONRPC[JSON-RPC 2.0 messages]
        Disc[Discovery]
        Prim[Primitives: Tools / Resources / Prompts]
        Notif[Notifications / Progress]
    end
    Outer --> Inner
```

---

## 4. Data layer protocol (the interesting part)

### 4.1 JSON-RPC 2.0

MCP uses JSON-RPC 2.0 as its underlying RPC protocol. Clients/servers send **requests** and respond; **notifications** are used when no response is required.

### 4.2 Statelessness & discovery (NEW in 2026-07-28 era)

MCP is a **stateless protocol**: every request contains all info needed to process it; servers infer nothing from previous requests. Every request carries the protocol version + relevant capabilities in its `_meta` field (e.g. `io.modelcontextprotocol/protocolVersion`, `clientInfo`, `clientCapabilities`). Clients should also identify themselves in `_meta`.

Servers advertise supported versions & capabilities through the mandatory **`server/discover`** request, which clients MAY send before any other request. Discovery responses are typically **cacheable** (ttlMs + cacheScope), so the flow need not repeat per request.

If a server doesn't support the requested version → it returns `UnsupportedProtocolVersionError` listing supported versions → client retries with a mutually supported version (or errors out).

### 4.3 Primitives (the heart of MCP)

Primitives define what clients and servers can offer each other.

**Server primitives (3):**

- **Tools** — executable functions the AI can invoke to perform actions (file ops, API calls, DB queries). Model-controlled.
- **Resources** — data sources providing contextual info (file contents, DB records, API responses). Application-controlled.
- **Prompts** — reusable templates structuring interactions (system prompts, few-shot examples). User-controlled.

Each primitive has methods for discovery (`*/list`), retrieval (`*/get`), and sometimes execution (`tools/call`). Listings are dynamic.

**Client primitives (server→client):**

- **Elicitation** — servers request additional info from users (`elicitation/create`). Two modes: form mode (structured data) and URL mode (out-of-band, for sensitive flows).
- **Deprecated as of 2026-07-28:**
  - **Sampling** — servers request LLM completions from the client (`sampling/createMessage`). New impls should call LLM provider APIs directly.
  - **Logging** — servers send log messages to clients. New impls should log to stderr (stdio) or use OpenTelemetry.

**Extensions** (optional, on top of core): e.g. **Tasks** extension lets servers return a durable handle for long-running requests (poll for status, retrieve result later).

### Visual: primitive control model

```mermaid
flowchart LR
    subgraph ServerPrims["Server Primitives"]
        T[Tools<br/>Model-controlled]
        R[Resources<br/>Application-controlled]
        P[Prompts<br/>User-controlled]
    end
    subgraph ClientPrims["Client Primitives"]
        E[Elicitation<br/>active]
        S[Sampling<br/>deprecated]
        L[Logging<br/>deprecated]
    end
    LLM[LLM / Host] --> T
    App[Host App] --> R
    User[User] --> P
    Server[Server] --> E
```

### 4.4 Notifications

Real-time notifications enable dynamic updates. Example: when a server's tools change, it sends `notifications/tools/list_changed`. Notifications are JSON-RPC 2.0 notifications (no `id`, no response expected).

Change notifications are **opt-in**: the client opens a long-lived `subscriptions/listen` stream naming the notification types it wants (e.g. `toolsListChanged: true`), and the server delivers matching notifications tagged with a `subscriptionId`. Best-effort (no delivery guarantees across reconnects); clients should also poll for freshness.

### Visual: notification opt-in flow

```mermaid
sequenceDiagram
    participant Client
    participant Server
    Client->>Server: subscriptions/listen (toolsListChanged: true)
    Server-->>Client: notifications/subscriptions/acknowledged (subscriptionId)
    Note over Server: tools change
    Server-->>Client: notifications/tools/list_changed (subscriptionId)
    Client->>Server: tools/list (refresh)
```

---

## 5. Worked example: data layer exchange (step-by-step)

The official example walks through a client talking to a server exposing tools. Key steps:

1. **Discovery** — client sends `server/discover` with `_meta` (protocolVersion, clientInfo, clientCapabilities). Server responds with `supportedVersions`, `capabilities`, `serverInfo`, `ttlMs`, `cacheScope`.
2. **Tool discovery** — client sends `tools/list` (optional `cursor` for pagination). Server returns `tools[]` with `name`, `title`, `description`, `inputSchema` (JSON Schema). Result is `resultType: complete` with `ttlMs`/`cacheScope` caching hints.
3. **Tool execution** — client sends `tools/call` with `name` + `arguments`. Server returns `content[]` (array of content blocks: text, image, resource, etc.).
4. **Real-time updates** — client opens `subscriptions/listen` with `notifications.toolsListChanged: true`. Server acks with `notifications/subscriptions/acknowledged` (carrying subscriptionId). On change, server pushes `notifications/tools/list_changed`. Client then re-calls `tools/list`.

### Visual: full exchange

```mermaid
sequenceDiagram
    participant Client
    participant Server
    Client->>Server: server/discover (_meta)
    Server-->>Client: supportedVersions + capabilities + ttlMs
    Client->>Server: tools/list
    Server-->>Client: tools[] (name, schema)
    Client->>Server: tools/call (name, args)
    Server-->>Client: content[]
    Client->>Server: subscriptions/listen (toolsListChanged)
    Server-->>Client: acknowledged (subscriptionId)
    Server-->>Client: notifications/tools/list_changed
    Client->>Server: tools/list (refresh)
```

How this works in AI apps: the host's MCP client manager connects to configured servers, stores discovered capabilities, registers tools into the LLM's tool registry, routes tool calls to the right server, and refreshes on notifications.

---

## 6. Key takeaways

- 3 participants: **Host** (app), **Client** (1 per server), **Server** (capability provider).
- 2 layers: **Data** (JSON-RPC protocol + primitives) over **Transport** (stdio / streamable HTTP).
- Protocol is **stateless**; version + capabilities ride in `_meta` on every request; `server/discover` is the up-front discovery RPC.
- Server primitives: **Tools, Resources, Prompts**. Client primitives: **Elicitation** (+ deprecated Sampling/Logging).
- Notifications are opt-in via `subscriptions/listen` streams.
- MCP standardizes context exchange only.

---

## 7. Self-check questions

1. List the 3 participants and their responsibilities.
2. Difference between local and remote MCP servers (transport + client count).
3. What are the two layers and what does each do?
4. Name the 3 server primitives and who controls each (model/application/user).
5. What is the client primitive that is NOT deprecated in 2026-07-28?
6. How do change notifications work (opt-in mechanism)?
7. Why is MCP called "stateless"?

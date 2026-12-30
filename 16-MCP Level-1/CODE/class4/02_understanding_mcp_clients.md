# Phase 1.2 — Understanding MCP Clients

> Protocol version: 2026-07-28

---

## 1. Host vs Client

- **Host** = the application users interact with (Claude.ai, an IDE). Manages overall UX and coordinates multiple clients.
- **Client** = the protocol-level component that handles ONE direct communication with ONE server.

The host creates one client per server. Understanding this distinction matters: the host is the app; the client is the connector.

### Visual: host coordinating clients

```mermaid
flowchart LR
    User --> Host[Host App<br/>Claude/IDE]
    Host --> C1[Client 1]
    Host --> C2[Client 2]
    C1 --> S1[Server A]
    C2 --> S2[Server B]
```

---

## 2. Core client features (server→client capabilities)

Clients may provide features to servers so server authors can build richer interactions:

| Feature         | Explanation                                                  | Status (2026-07-28) |
| --------------- | ------------------------------------------------------------ | ------------------- |
| **Elicitation** | Servers request specific info from users during interactions | Active              |
| **Roots**       | Clients specify which directories servers should focus on    | **Deprecated**      |
| **Sampling**    | Servers request LLM completions through the client           | **Deprecated**      |

---

## 3. Elicitation (the active client primitive)

Elicitation enables servers to **request specific information from users on demand**, instead of requiring all info up front or failing when data is missing. Servers pause operations to request specific inputs.

### Two modes

- **Form mode** — server asks client to collect structured data from user. Request includes a schema; client builds a form and validates response.
- **URL mode** — server provides a URL for user to open. Interaction happens out-of-band; data never passes through the client. Suitable for sensitive flows (credential entry, third-party OAuth).

### MRTR flow (Multi Round-Trip Requests)

When a server needs user input while processing a request (e.g. `tools/call`), it responds with an `InputRequiredResult` whose `inputRequests` carries one or more `elicitation/create` requests. The client gathers input and **retries** the original request, attaching collected `inputResponses` and echoing any `requestState`.

### Visual: elicitation flow

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant Server
    Client->>Server: tools/call (id:1)
    Note over Server: needs more info
    Server-->>Client: InputRequiredResult + elicitation/create
    Client->>User: present elicitation UI
    User-->>Client: provide info
    Client->>Server: tools/call (id:2, inputResponses)
    Server-->>Client: final result
```

### Elicitation request example (inside InputRequiredResult.inputRequests)

```json
{
  "method": "elicitation/create",
  "params": {
    "mode": "form",
    "message": "Please confirm your Barcelona vacation booking details:",
    "requestedSchema": {
      "type": "object",
      "properties": {
        "confirmBooking": {
          "type": "boolean",
          "description": "Confirm booking (Flights+Hotel=$3000)"
        },
        "seatPreference": {
          "type": "string",
          "enum": ["window", "aisle", "no preference"]
        },
        "roomType": {
          "type": "string",
          "enum": ["sea view", "city view", "garden view"]
        },
        "travelInsurance": {
          "type": "boolean",
          "default": false,
          "description": "Add insurance ($150)"
        }
      },
      "required": ["confirmBooking"]
    }
  }
}
```

### User interaction model

- **Request presentation**: client shows which server is asking, why, and how info will be used. Message explains purpose; schema gives structure/validation.
- **Response options**: user provides info via UI controls, declines with optional explanation, or cancels entire operation. Client validates against schema before returning.
- **URL handling**: for URL mode, client shows full URL and gathers explicit consent before opening; never fetches automatically. Client only learns whether user consented; interaction stays between user and target site.
- **Privacy**: servers MUST NOT use form mode to request sensitive info (passwords, API keys, tokens, payment credentials) — those belong in URL mode (out-of-band, never through client/LLM context). Clients warn about suspicious requests and let users review form data before sending.

### Travel example

A booking server, when user selects Barcelona package, elicits final approval + missing details (trip summary, seat/room prefs, insurance). As booking progresses, elicits contact info (traveler details, special requests, emergency contact).

---

## 4. Roots (deprecated 2026-07-28)

> ⚠️ Roots are deprecated as of 2026-07-28 and scheduled for removal. New impls should pass directories/files via tool params, resource URIs, or server config.

### What roots were

Roots define **filesystem boundaries** for server operations, letting clients specify which directories servers should focus on. They consist of `file://` URIs indicating directories where servers can operate. They are a **coordination mechanism**, NOT a security boundary (actual security enforced at OS level via permissions/sandboxing).

### Root structure

```json
{
  "uri": "file:///Users/agent/travel-planning",
  "name": "Travel Planning Workspace"
}
```

### Rules

- Exclusively filesystem paths, always `file://` scheme.
- Help servers understand project boundaries, workspace organization, accessible directories.
- List can change as users work with different projects/folders; servers pick up updated boundaries on next `roots/list` request.
- Spec requires servers "SHOULD respect root boundaries" (not MUST enforce), because servers run code the client cannot control.

### Travel example

Client provides roots: `file:///Users/agent/travel-planning` (main workspace), `file:///Users/agent/travel-templates` (templates), `file:///Users/agent/client-documents` (passports). If agent opens archive folder, client adds it to roots list; server sees new boundary on next request.

### Design philosophy

Roots work best when servers are trusted/vetted, users understand their advisory nature, goal is preventing accidents not stopping malicious behavior. Excel at context scoping, accident prevention, workflow organization.

### User interaction

- **Automatic root detection**: opening folders exposes them as roots.
- **Manual root configuration**: advanced users specify roots (e.g. add `/travel-templates`, exclude financial records).

---

## 5. Sampling (deprecated 2026-07-28)

> ⚠️ Sampling is deprecated as of 2026-07-28. New impls should integrate directly with LLM provider APIs.

### What sampling was

Sampling allowed servers to request **LLM completions through the client**, enabling agentic behaviors while keeping the client in control of permissions/security. Servers didn't need to integrate/pay for AI models directly.

### How it worked

- Follows the same MRTR flow as elicitation: server responds with `InputRequiredResult` carrying a `sampling/createMessage` request.
- Sampling requests occur within context of other ops (e.g. a tool analyzing data) and are processed as separate model calls → clear boundaries, efficient context window use.
- Servers can also request **tool use during sampling** by including a `tools` array + optional `toolChoice` in the request. Tool defs scoped to that sampling request; need not correspond to server's exposed tools. Clients declare support via `sampling.tools` capability; servers must not send tool-enabled sampling requests to clients that haven't declared it.

### Visual: sampling flow

```mermaid
sequenceDiagram
    participant LLM
    participant User
    participant Client
    participant Server
    Client->>Server: tools/call (id:1)
    Note over Server: needs LLM completion
    Server-->>Client: InputRequiredResult + sampling/createMessage
    Client->>User: present for approval
    User-->>Client: approve/modify
    Client->>LLM: forward approved request
    LLM-->>Client: generation
    Client->>User: present response for approval
    User-->>Client: approve/modify
    Client->>Server: tools/call (id:2, inputResponses)
    Server-->>Client: final result
```

### Request parameters example

```json
{
  "messages": [
    {
      "role": "user",
      "content": {
        "type": "text",
        "text": "Analyze these flight options and recommend the best choice:\n[47 flights...]\nUser preferences: morning departure, max 1 layover"
      }
    }
  ],
  "modelPreferences": {
    "hints": [{ "name": "claude-sonnet-4-20250514" }],
    "costPriority": 0.3,
    "speedPriority": 0.2,
    "intelligencePriority": 0.9
  },
  "systemPrompt": "You are a travel expert helping users find the best flights...",
  "maxTokens": 1500
}
```

### Travel example: flight analysis tool

A `findBestFlight` tool gathers 47 flight options, then requests AI assistance to analyze trade-offs (cheaper red-eye vs convenient morning). Client initiates sampling; AI evaluates; tool presents top 3 recommendations.

### User interaction model

- Approval controls: explicit user consent; clients show what server wants to analyze and why; users approve/deny/modify.
- Transparency: clients display exact prompt, model selection, token limits; users review AI responses before return.
- Configuration: model preferences, auto-approval for trusted ops, or approval for everything; redact sensitive info.
- Security: clients implement rate limiting and validate all message content; human-in-the-loop prevents compromise.

---

## 6. Key takeaways

- Host = app; Client = one-connector-per-server.
- Active client primitive in 2026-07-28: **Elicitation** (form + URL modes, MRTR).
- Deprecated: **Roots** (filesystem boundaries, advisory) and **Sampling** (LLM completions via client).
- Privacy rule: sensitive data must use URL-mode elicitation, never form mode.

---

## 7. Self-check questions

1. What is the difference between host and client?
2. Name the two elicitation modes and when to use each.
3. What is MRTR and how does elicitation use it?
4. Why is form mode forbidden for passwords/API keys/tokens?
5. Why were roots deprecated and what replaces them?
6. Why was sampling deprecated and what replaces it?
7. How does tool use during sampling work, and what capability must the client declare?

# Phase 3.3 — Client Best Practices

> Protocol version: 2026-07-28

---

## 1. Problem statement

As MCP hosts connect to more servers, they accumulate hundreds/thousands of tools. Naive approaches break down:

- Loading every tool definition upfront wastes tokens, increases latency, degrades model performance.
- Passing large intermediate results through the model between sequential tool calls compounds the problem.

Two patterns address this:

1. **Progressive Discovery** — controls _when_ tool definitions enter context.
2. **Programmatic Tool Calling (Code Mode)** — controls _how_ tools are invoked.

---

## 2. Progressive Tool Discovery

Naive hosts pass all tool definitions to the model at the start of each conversation. With dozens of servers / hundreds of tools, definitions alone can consume most of the context window before the model reads the user's message.

Progressive discovery avoids this:

- Host fetches tool definitions via `tools/list` as normal, but **defers** injecting them into model context.
- Host provides a lightweight `search_tools` meta-tool to the model.
- Host loads full definitions into context only as needed.

### When to use

Best when tool definitions take large parts of the context window. For a small set, loading all is fine. Implement thresholds (e.g., 1%-5% of context window) to switch.

### Choosing a discovery strategy

- **Keyword-based** (BM25, regex) — simple, effective for descriptive names/descriptions.
- **Embedding-based** — vector similarity; handles synonyms/semantic matching better.
- **Subagent-based** — a small/fast model (Claude Haiku, Gemini Flash) selects tools; works very well but costlier.
- **Hybrid** — combine (score across keyword+embedding rankings, or pick by use-case/query).

Some providers offer built-in tool search (OpenAI, Anthropic). Prefer platform tool search when available; build custom when not, or for specialized retrieval (domain ranking, access-control filtering).

### Three-layer pattern (custom search-based)

**Layer 1 — Catalog.** Host exposes meta-tools for searching capabilities. `search_tools({query})` returns matching tool names + brief descriptions (name + one-line only).

```ts
search_tools({ query: "update salesforce record" })
→ [
    { name: "salesforce_updateRecord", description: "Update fields on a Salesforce object" },
    { name: "salesforce_upsertRecord", description: "Insert or update based on external ID" }
  ]
```

**Layer 2 — Inspect.** Model fetches full definition (input/output schema, docs) for that one tool only.

```ts
get_tool_details({ name: "salesforce_updateRecord" })
→ { name, description, inputSchema: {...} }
```

**Layer 3 — Execute.** Model calls the tool with full knowledge, having loaded only needed definitions.

This reduces token usage dramatically and can improve tool-selection accuracy.

### Visual: progressive discovery

```mermaid
sequenceDiagram
    participant Model
    participant Host
    participant Server
    Model->>Host: search_tools("CRM")
    Host-->>Model: candidate tool names + 1-line desc
    Model->>Host: get_tool_details(name)
    Host-->>Model: full schema for that tool
    Model->>Host: call_tool(name, args)
    Host->>Server: tools/call
    Server-->>Host: result
    Host-->>Model: result
```

### Dynamic server management

Discovery extends to entire servers: maintain a registry of available servers + high-level descriptions; connect to a server only when the model needs it; disconnect when no longer relevant, freeing context.

```mermaid
sequenceDiagram
    participant Model
    participant Host
    participant Registry
    participant Server
    Model->>Host: search_available_servers("CRM")
    Host->>Registry: query
    Registry-->>Host: Salesforce server (not connected)
    Host-->>Model: available
    Model->>Host: enable_server("salesforce")
    Host->>Server: server/discover + tools/list
    Server-->>Host: capabilities + tools
    Host-->>Model: connected
    Note over Model: task complete
    Model->>Host: disable_server("salesforce")
    Host-->>Model: disconnected, context freed
```

Works well for general-purpose agents where intent isn't known upfront. Combined with agent skills, a skill file can declare which MCP servers it needs; host connects them only when that skill is invoked.

### Implementation guidelines

| Guideline                    | Rationale                                                                                                             |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Offer multiple detail levels | Let model choose name-only / name+desc / full-schema.                                                                 |
| Cache tool definitions       | Memoize host-side so re-injecting doesn't need another `tools/list`. Separate from what's currently in model context. |
| Refresh on `list_changed`    | Re-index search catalog when server sends `notifications/tools/list_changed`.                                         |
| Group tools by server        | Present organized by source server so model reasons about related capabilities.                                       |

### Caching

Each list result, `server/discover`, and `resources/read` carries `ttlMs` and `cacheScope` hints. Follow them per the caching utility. Treat a cached list as stale once a `list_changed` notification arrives, even before TTL expires.

### Interaction with prompt caching

Most providers cache the prompt prefix including the `tools` array. Adding/removing tool definitions mid-conversation invalidates that cache; the miss can cost more tokens than the definitions removed. To preserve caching:

- Append newly discovered definitions after the cache breakpoint rather than re-sorting `tools`, OR route every call through a single stable `call_tool({name, args})` meta-tool so the array never changes.
- Treat server disconnection as a conversation-boundary operation, not per-turn.
- Consult your provider's caching docs alongside tool-search links.

---

## 3. Programmatic Tool Calling (Code Mode)

With direct tool calling, every invocation is a round trip: model generates tool call, client executes, full result flows back into model context. Chaining multiple tools (read doc, transform, write elsewhere) passes every intermediate result through the model — consuming tokens and adding latency even when irrelevant.

Programmatic tool calling (code mode): the model writes code that calls tools. Code runs in a **sandboxed** environment; only the final result returns to the model. Requires implementing a sandbox.

### How it works

**Step 1 — Generate a programmatic API from MCP schemas.** Host reads each server's tool definitions and produces typed functions from each tool's args + `outputSchema`:

```ts
interface LogEntry {
  timestamp: string;
  message: string;
  level: string;
}

function logging_getLogs(input: {
  level: "error" | "warn" | "info";
  since: number;
}): Promise<{ entries: LogEntry[] }> {
  return mcp.callTool<{ entries: LogEntry[] }>("logging_getLogs", input);
}
function ticketing_createIssue(input: {
  title: string;
  body?: string;
  priority: "low" | "medium" | "high";
}): Promise<{ issueId: string }> {
  return mcp.callTool<{ issueId: string }>("ticketing_createIssue", input);
}
```

MCP servers may provide optional `outputSchema` per tool. When present, host produces precise return types. When absent: use a generic type and move on (real fix is server authors providing `outputSchema`), or extract a typed result using a fast model (Claude Haiku / Gemini Flash) via a host-brokered `extract(value, ExpectedType)` helper — adds per-call latency, can hallucinate/drop fields, validate before use.

**Step 2 — The model writes code against these APIs.** Single script instead of separate calls. Example: "find all error logs from past hour and file a ticket for each unique error."

```ts
const logs = await logging_getLogs({
  level: "error",
  since: Date.now() - 3600000,
});

const uniqueErrors = new Map<string, LogEntry>();
for (const log of logs.entries) {
  if (!uniqueErrors.has(log.message)) uniqueErrors.set(log.message, log);
}

for (const [message, log] of uniqueErrors) {
  await ticketing_createIssue({
    title: `Error: ${message}`,
    body: `First seen: ${log.timestamp}\nOccurrences: ${logs.entries.filter((l) => l.message === message).length}`,
    priority: "high",
  });
}
console.log(
  `Filed ${uniqueErrors.size} tickets from ${logs.entries.length} error logs`,
);
```

Filtering/dedup happen in the sandbox, not the model context.

**Step 3 — The sandbox executes the code.** Function calls intercepted and routed back to the appropriate MCP server through the host broker. Log data and ticket creation flow directly between servers, never entering model context. Only `console.log` output (single summary line) returns to the model.

### Choosing a sandbox

| Sandboxed language | Runtime / Library    | Host language     | Approach                                                                      |
| ------------------ | -------------------- | ----------------- | ----------------------------------------------------------------------------- |
| JavaScript         | Deno, `isolated-vm`  | Rust / Node / CLI | V8-based runtimes with fine-grained permissions; can disable all permissions. |
| Python             | Monty (experimental) | Rust              | Minimal Python interpreter built for AI; no I/O by default.                   |
| TypeScript         | pctx (early-stage)   | Python / Rust     | Incorporates code-mode concepts as a library.                                 |
| Any (via Wasm)     | Wasmtime             | Rust / C / Go     | Compile any language to Wasm with capability-based security.                  |

Evaluate maturity for your use case. Integration pattern is the same: host injects function stubs, intercepts calls over in-process/stdio channel (network permissions fully denied), dispatches as `tools/call`.

### Execution architecture

```mermaid
flowchart LR
    subgraph Host["MCP Host"]
        A[LLM] -->|writes code| B[Sandbox]
        B -->|function call| C[MCP Client]
        C -->|return value| B
        B -->|console output| A
    end
    C -->|tool call| D[MCP Server A]
    C -->|tool call| E[MCP Server B]
    D -->|result| C
    E -->|result| C
```

- **Sandbox**: runs model-generated code in isolation, no direct network access; only interface is function stubs routing calls to host.
- **Host**: broker. Receives function calls, maps to correct MCP server, executes tool call, returns result to sandbox. Holds auth tokens/credentials; never exposes to generated code.
- **Model**: sees only what sandbox returns (console.log output or final return value). Precise control over what enters context.

### Security considerations

- **Per-call authorization**: broker is still the MCP host for spec purposes. Apply same human-in-the-loop confirmation policy to sandbox-originated calls as direct calls. Approving the script does NOT grant blanket approval for every runtime tool call; hosts may grant categorical approval (e.g., "allow `ticketing_createIssue` for this script run") but broker must still evaluate each call against that grant.
- **Cross-server data flow**: tool results from one server are untrusted input to another. Broker applies same input-review policy to brokered calls; output truncation alone does not prevent exfiltration.
- **Network isolation**: sandbox has no direct network access; all external communication through host broker enforcing authorization/access control.
- **No credential exposure**: API keys/tokens held by host; generated code calls typed functions; host adds authentication when forwarding.
- **Resource limits**: timeouts and memory limits on sandbox execution to prevent runaway scripts.
- **Output filtering**: validate and truncate sandbox console output before feeding to model.

### Error handling

MCP tool errors arrive as a successful response with `isError: true` (not a transport failure). Generated wrappers should convert this into a thrown exception so model-authored code can use `try`/`catch`. If an uncaught error terminates the script, surface it as the script's result so the model can self-correct; the model is responsible for reporting any partial side effects already committed.

---

## 4. Combining both patterns

Progressive discovery and programmatic tool calling work well together. The model uses discovery tools to identify needed tools, loads their schemas, then writes a single script calling multiple tools in one execution pass. This minimizes both token cost of tool definitions AND token cost of tool results, keeping model context focused on reasoning rather than passing data through it.

### Visual: combined

```mermaid
flowchart LR
    A[Model] -->|1 discover| B[search_tools]
    B --> C[load schemas]
    C --> D[write script]
    D --> E[Sandbox executes]
    E --> F[only summary returns]
    F --> A
```

---

## 5. Self-check questions

1. What are the two scaling patterns, and what does each control?
2. When should you switch from loading all tools to progressive discovery?
3. Name the four discovery strategies.
4. Describe the three layers (Catalog / Inspect / Execute).
5. How does dynamic server management work, and why pair it with agent skills?
6. Why can mid-conversation tool-definition changes hurt prompt caching, and how to mitigate?
7. What is programmatic tool calling, and what does the model actually receive?
8. Why must the sandbox have no direct network access?
9. How should MCP tool errors (`isError: true`) be surfaced to model-authored code?
10. How do the two patterns combine for maximum token savings?

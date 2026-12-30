# Phase 2.2 — Connect to Remote MCP Servers

> Protocol version: 2026-07-28

---

## 1. What & why

Remote MCP servers are hosted on the internet (not your machine). They expose tools/prompts/resources to clients over the network. Advantages: accessible from any MCP client with internet; no per-device install; ideal for web-based AI apps, ease-of-use integrations, server-side processing/auth.

## 2. Custom Connectors (Claude example)

Custom Connectors are the bridge between Claude and remote MCP servers. They let you connect Claude to third-party remote servers or your own. With them you can:

- Connect to existing remote MCP servers provided by third parties.
- Build your own remote MCP server to connect with any tool.

## 3. Connecting step-by-step (Claude)

**1. Navigate to Connector Settings** — Claude Desktop: `Ctrl+Comma` or top-left menu → File → Settings. Browser: `⌘⇧,` (macOS) or profile icon → Settings. Then click "Connectors" in sidebar.

**2. Add a Custom Connector** — click "Add" (top-right) → "Add custom connector". Enter the remote MCP server URL (must include `https://` and path), e.g. `https://example-server.modelcontextprotocol.io/mcp`. Click "Add".

**3. Complete Authentication** — most remote servers require auth (OAuth, API keys, username/password). Follow prompts; may redirect to third-party provider. After auth, Claude establishes secure connection.

**4. Access Resources and Prompts** — click "Add files, connectors, and more /" (bottom-left of input) → hover "Connectors" → "Add to <Server>" → attachment menu lists available resources/prompts → select items to include in conversation.

**5. Configure Tool Permissions** — in Connectors settings, click connected server → enable/disable specific tools, set usage limits, configure security params.

### Visual: remote connection flow

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant Remote[Remote MCP Server]
    User->>Claude: Add custom connector (URL)
    Claude->>Remote: connect (Streamable HTTP)
    Remote-->>Claude: auth challenge
    Claude->>User: auth prompts
    User-->>Claude: credentials
    Claude->>Remote: authenticate
    Remote-->>Claude: session + capabilities
    Claude-->>User: tools/resources available
```

## 4. Best practices

- **Security**: verify authenticity before connecting; only trusted sources; review permissions during auth; be cautious granting access to sensitive data/systems.
- **Managing multiple connectors**: connect to many simultaneously; organize by purpose/project; regularly review & remove unused connectors.

### Visual: local vs remote

```mermaid
flowchart LR
    subgraph Local["Local (stdio)"]
        L1[Installed on device]
        L2[Direct process]
        L3[Filesystem access]
    end
    subgraph Remote["Remote (Streamable HTTP)"]
        R1[Hosted on internet]
        R2[OAuth / API keys]
        R3[Any client w/ internet]
    end
```

## 5. Next steps

- Build your own remote server
- Explore available servers
- Connect local servers
- Understand architecture

---

## 6. Self-check questions

1. What transport do remote MCP servers use?
2. What is a Custom Connector?
3. List the 5 steps to connect a remote server in Claude.
4. How do you access a remote server's resources/prompts in a conversation?
5. Where do you configure tool permissions for a connected remote server?
6. Name two security best practices for remote servers.

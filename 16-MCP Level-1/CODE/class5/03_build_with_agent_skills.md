# Phase 2.3 — Build with Agent Skills

> Protocol version: 2026-07-28

---

## 1. What are agent skills?

**Agent skills** are portable instruction sets that give AI coding assistants domain knowledge for a task. For MCP development, they encode design decisions (deployment model, tool patterns, auth) so your agent can interrogate your use case and scaffold a fitting server.

## 2. Available skills: `mcp-server-dev` plugin

Reference set available as the `mcp-server-dev` plugin (anthropics/claude-plugins-official). Three composing skills:

| Skill              | Purpose                                                                                                         |
| ------------------ | --------------------------------------------------------------------------------------------------------------- |
| `build-mcp-server` | Entry point. Interrogates use case, picks deployment model + tool-design pattern, routes to specialized skills. |
| `build-mcp-app`    | Adds interactive UI widgets (forms, pickers, dashboards) rendered inline in chat.                               |
| `build-mcpb`       | Packages a local stdio server with its runtime so users install without Node/Python.                            |

Each skill ships a `SKILL.md` plus a `references/` folder (auth flows, tool-design patterns, widget templates, manifest schemas) the agent reads on demand. Files follow the open format and work with any agent implementing the standard.

Install in Claude Code:

```bash
/plugin marketplace add anthropics/claude-plugins-official
/plugin install mcp-server-dev
```

For other agents, check skills/extensions catalog, or clone skill directories into agent's skills location.

### Visual: skill composition

```mermaid
flowchart TB
    Entry[build-mcp-server<br/>entry point / discovery] --> App[build-mcp-app<br/>UI widgets]
    Entry --> Bundle[build-mcpb<br/>package w/ runtime]
    Entry --> Remote[Remote Streamable HTTP<br/>default for cloud APIs]
    Entry --> Local[Local stdio<br/>prototyping]
```

## 3. Start a build

Ask your agent to help build an MCP server. Entry skill triggers on natural-language requests or direct invocation. It runs a short discovery phase before writing code. Expect questions about:

- **What it connects to** — cloud API, local process, filesystem, hardware
- **Who will use it** — just you, team, or anyone who installs
- **Action surface size** — handful of ops vs wrapping a large API
- **User interaction needs** — plain text results, structured input via elicitation, or rich UI widgets
- **Upstream auth** — API keys, OAuth 2.0, or none

## 4. Deployment paths (4)

Based on discovery, skill recommends one of four paths and scaffolds accordingly:

1. **Remote Streamable HTTP** — default for cloud API wrappers. Zero install friction, one deployment serves all users, OAuth flows work properly (server handles redirects/token storage). Scaffolds for Cloudflare Workers + portable Express/FastMCP.
2. **MCP Apps** — extends server with interactive widgets in chat (searchable pickers, charts, live dashboards). Hands off to `build-mcp-app` when elicitation's flat-form constraints don't fit.
3. **MCP Bundles (MCPB)** — packages local server + runtime as single `.mcpb` archive; users install without Node/Python. Use when server must touch user's machine (local files, desktop apps, localhost services). Hands off to `build-mcpb`.
4. **Local stdio** — prototyping, with upgrade path to MCPB for distribution.

## 5. Next steps after scaffolding

Iterate on tool descriptions & error handling, then test and ship:

- **MCP Inspector** — test tools/resources/prompts interactively.
- **Connect to a client** — wire server via local or remote config.
- **Publish to Registry** — make server discoverable.

---

## 6. Self-check questions

1. What is an agent skill?
2. Name the three skills in `mcp-server-dev` and their purposes.
3. What five things does the discovery phase ask about?
4. Name the four deployment paths and when each is used.
5. When would you choose MCPB over remote Streamable HTTP?
6. What are the three next steps after scaffolding?

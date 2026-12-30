# Phase 0.1 - What is the Model Context Protocol (MCP)?

> Protocol version: 2026-07-28

---

## 1. Definition

**MCP (Model Context Protocol)** is an **open-source standard** for connecting **AI applications** to **external systems**.

Before MCP, every AI app that wanted to talk to a data source, tool, or workflow had to write a custom integration. MCP replaces that N×M mess with a single, standardized protocol - one client implementation can talk to any MCP server, and one server can serve any MCP client.

Analogy used by the spec: **MCP is like USB-C for AI applications**. Just as USB-C standardized how electronic devices connect, MCP standardizes how AI applications connect to external systems.

### Visual: USB-C analogy

```mermaid
flowchart LR
    subgraph Before["Before MCP (N x M custom integrations)"]
        A1[AI App A] --> S1[Server 1]
        A1 --> S2[Server 2]
        A2[AI App B] --> S1
        A2 --> S2
    end
    subgraph After["After MCP (one standard)"]
        B1[AI App A] -- MCP --> M[MCP Protocol]
        B2[AI App B] -- MCP --> M
        M --> T1[Server 1]
        M --> T2[Server 2]
    end
```

Official diagram:

![MCP simple diagram](https://mintcdn.com/mcp/bEUxYpZqie0DsluH/images/mcp-simple-diagram.png?fit=max&auto=format&q=85)

---

## 2. What external systems?

MCP lets AI applications reach three kinds of things:

1. **Data sources** - local files, databases, knowledge bases, APIs.
2. **Tools** - search engines, calculators, code executors, booking systems, etc.
3. **Workflows** - specialized prompts / templates for recurring tasks.

So an LLM that previously could only "chat" can now read your files, query your DB, call your APIs, and run multi-step workflows - through one uniform protocol.

### Visual: the three capabilities

```mermaid
flowchart TD
    MCP[MCP Server] --> D[Data Sources<br/>files, DBs, APIs]
    MCP --> T[Tools<br/>search, calc, exec]
    MCP --> W[Workflows<br/>prompt templates]
    D --> LLM[AI Application / LLM]
    T --> LLM
    W --> LLM
```

---

## 3. What MCP can enable (real-world examples)

- **Personalized assistants** - an agent reads your Google Calendar + Notion and acts as a real assistant.
- **Coding agents** - Claude Code generating a full web app from a Figma design.
- **Enterprise chatbots** - one chatbot querying multiple org databases so users can analyze data in natural language.
- **Creative/physical** - AI generating 3D designs in Blender and sending them to a 3D printer.

The point: MCP turns LLMs from "text generators" into "agents that can act on the real world."

---

## 4. Why MCP matters (by role)

| Role                 | Benefit                                                                                                   |
| -------------------- | --------------------------------------------------------------------------------------------------------- |
| **Developers**       | Less dev time & complexity when building/integrating AI apps or agents. Build once, integrate everywhere. |
| **AI apps / agents** | Gain access to a whole ecosystem of data sources, tools, and apps → richer capabilities & better UX.      |
| **End-users**        | More capable assistants that can access their data and take actions on their behalf (with consent).       |

### Visual: benefit triangle

```mermaid
flowchart TB
    Dev[Developers<br/>build once, integrate everywhere] --> Eco[MCP Ecosystem]
    App[AI Apps/Agents<br/>access data+tools+workflows] --> Eco
    User[End Users<br/>capable assistants with consent] --> Eco
```

---

## 5. Broad ecosystem support

MCP is an **open protocol** supported across many hosts and servers:

- AI assistants: Claude, ChatGPT
- Dev tools: VS Code (Copilot), Cursor, MCPJam
- Many community-built servers (filesystem, DB, GitHub, Slack, calendar, etc.)

Because it's open and standardized, you write an MCP server once and it works in every compatible host.

### Visual: host ↔ server matrix

```mermaid
flowchart LR
    subgraph Hosts
        H1[Claude]
        H2[ChatGPT]
        H3[VS Code]
        H4[Cursor]
    end
    subgraph Servers
        S1[Filesystem]
        S2[Database]
        S3[GitHub]
        S4[Slack]
    end
    H1 & H2 & H3 & H4 -- MCP --> S1 & S2 & S3 & S4
```

---

## 6. Core idea recap (one paragraph)

MCP is a protocol (JSON-RPC 2.0 based) that sits between an AI application (the **host**) and external capabilities (the **server**). The host creates one **client** per server. Through that client it can **discover** what the server offers (tools, resources, prompts) and **invoke** them. The protocol also supports real-time notifications so servers can push updates. MCP only standardizes _context exchange_ - it does NOT dictate how the host uses LLMs or manages context.

---

## 7. Where to go next

- Architecture → `Phase 0.2 - Architecture overview`
- Then Phase 1 (server/client concepts, versioning).

---

## 8. Self-check questions

1. In one sentence, what is MCP?
2. Name the three kinds of things an MCP server can expose.
3. Who are the three participants (host, client, server) and what is each?
4. What does MCP NOT dictate?
5. Give two real-world examples of what MCP enables.

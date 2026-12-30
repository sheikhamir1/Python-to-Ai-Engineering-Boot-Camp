## Development Patterns and SDKs

Using official software development kits (**SDKs**) across programming environments such as **Python**, **TypeScript**, and **Go**, combined with rapid prototyping frameworks like **FastMCP**, enables developers to streamline the integration of AI models with underlying data sources and tools. This section explores these official **SDKs**, development patterns, and architectural considerations for rapidly moving from prototyping to production-grade deployments.

---

### Ecosystem Overview and SDK Maturity

The protocol was released with software development kits (**SDKs**) in programming languages including **Python** ("Python (programming language)"), **TypeScript**, **C#** ("C Sharp (programming language)") and **Java** ("Java (programming language)") and examples of MCP server implementations [^86]. Official SDKs are available now in **Python**, **TypeScript**, **Java**, **C++**, **Rust**, **Kotlin**, and **Swift** with community SDKs for **Go** and others following [^115].

> **SDK maturity**: Official **TypeScript** and **Python** SDKs tend to lead; **Go** SDK is evolving. Prefer official SDKs; pin versions. [^91]

When selecting a programming language, developers weigh specific platform characteristics:
- **Python**: Fastest iteration, rich data/ML ecosystem, great async I/O for network‑bound tools. Mind **GIL** for CPU tasks and cold‑start time [^88].
- **Go**: Single static binary, low memory footprint, strong concurrency model. Excellent for high‑throughput, low‑latency services [^89].
- **TypeScript/Node**: Mature ecosystem for web/API tooling, first‑class async I/O, easy JSON handling. Good for API wrappers [^90].

Developers can use any programming language that can print to stdout or serve an HTTP endpoint, allowing them to choose their preferred language and technology stack [^44].

| Language Stack | Core Strengths | Ideal Use Case | SDK Status |
| :--- | :--- | :--- | :--- |
| **Python** | Fastest iteration, ML ecosystem, async I/O | AI agents, custom data connectors | Mature / Official [^88] |
| **TypeScript / Node** | Web/API tooling, JSON handling, async I/O | API wrappers, web-based servers | Mature / Official [^90] |
| **Go** | Single static binary, low memory footprint, concurrency | High-throughput, low-latency services | Evolving / Community-led [^89] |

---

### Rapid Prototyping with FastMCP

Building a custom MCP server follows a repeatable formula: **FastMCP instance → decorated tool functions → transport selection → run** [^33]. You can build one in **Python** with **FastMCP** in a few dozen lines, then connect it to **Claude Desktop** or **Cursor** over `stdio` [^30].

The `custom_mcp_server` project proves this can be achieved in under 80 lines [^34]. The `custom_mcp_server/email` example proves that a working server can be as concise as 80 lines — two `@mcp.tool()` functions and a `mcp.run()` call [^43].

#### Step-by-Step Implementation Flow
To implement one **MCP** server, specific design requirements must be followed:
1. Create the **MCP client** [^20].
2. Create the **MCP servers** [^20].
3. Implement tools inside the **MCP servers** using backend APIs [^20].
4. Utilize asynchronous programming, as without asynchronous programming this will not work [^22].

---

### Language-Specific Development Patterns

#### Python Implementation Patterns
For Python environments, project setup requires declaring `mcp[cli]` as a dependency (version ≥1.6.0) inside `pyproject.toml` [^36]. The `[cli]` extra installs the `mcp` command-line tooling needed for development and testing [^37]. Developers also add domain-specific dependencies — for an email server, this meant `httpx` and `requests` alongside the MCP SDK [^38].

When integrating with orchestrators like **LangGraph**, system configurations combine agentic orchestration with structured tool, prompt, and resource management [^4]:

```python
def load_mcp_servers_sync(config_path: str): """Synchronous wrapper for loading MCP servers.""" return asyncio.run(load_mcp_servers_from_config(config_path))
```
[^5]

In `chatbot.py`, developers create a `LangGraphChatbot` class that builds and runs the graph [^6] using state definitions:
```python
class State(TypedDict): messages: Annotated[list, add_messages]
```
[^7]

The `__init__` method sets up the LLM and loads all the tools (both custom and **MCP**) [^8]. Tools defined in an **MCP** server are converted into **LangChain** tools using loader functions so they can be used directly in a `LangGraph` agent [^19]:
```python
tools = await client.get_tools()
```
[^10]

#### TypeScript and Node.js Patterns
For **TypeScript** teams, `mcp-framework` offers the best balance of productivity and flexibility [^105], boasting over 3.3 million npm downloads for `mcp-framework` alone, making it the most widely adopted **TypeScript MCP** framework [^107]. Modern environments execute **TypeScript** directly without a compilation step on Node.js 23 or higher [^50]:

```bash
npm install
npm run dev
```
[^45, ^52]

#### Go SDK Quickstart Pattern
Building with the **Go SDK** follows a standard module initialization and server structuring process [^27]:

```go
package main  import (
  "cmp"
  "context"
  "encoding/json"
  "fmt"
  "io"
  "log"
  "net/http"
  "strings"
   "github.com/modelcontextprotocol/go-sdk/mcp"
)  const (
  NWSAPIBase = "..."
  UserAgent = "weather-app/1.0"
) 
```
[^28]

---

### Architecture and Deployment Classifications

When mapping out server topologies, deployments typically fall into three operational archetypes [^39, ^40, ^41]:

- **Custom Server**: Built in-house using `stdio` transport, consumed via OpenAI Agents SDK (`MCPServerStdio`), for specialized internal systems and business-specific logic [^39, ^42, ^131].
- **Pre-built Server**: Community-packaged solutions deployed via `stdio` (`npx`/`docker`), integrated through OpenAI Agents SDK or Agno (`MCPTools`) [^40].
- **Remote Server**: Hosted services using Streamable HTTP transport accessed via `MCPServerStreamableHttp` or Agno [^41].

```
┌───────────────────────────┐      stdio / HTTP      ┌───────────────────────────┐
│     Host / MCP Client     │ ──────────────────────>│        MCP Server         │
│  (Claude Desktop, Cursor, │                        │ (FastMCP / Python / TS /  │
│      LangGraph Agent)     │ <──────────────────────│            Go)            │
└───────────────────────────┘      JSON-RPC          └───────────────────────────┘
```

---

### Sources
- MCP 101: Understanding the Model Context Protocol - https://www.itential.com/resource/blog/mcp-101-understanding-the-model-context-protocol
- The future of MCP: 2026 roadmap, enterprise adoption, and what comes next - https://toloka.ai/blog/the-future-of-mcp-enterprise-adoption
- How Model Context Protocol (MCP) actually works - https://www.youtube.com/watch?v=cGuyrANVi4A
- MCP vs API: When to Use Each (and Why You Need Both) - https://www.mitiga.io/blog/mcp-vs-api
- MCP Explained Simply — What It Is and Why It Exists - https://www.youtube.com/watch?v=oblaHqULUHk
- Shopify MCP Server Guide: Building for Agentic Commerce 2026 - https://wearepresta.com/shopify-mcp-server-the-standardized-interface-for-agentic-commerce-2026
- MCP vs API - https://www.apideck.com/blog/mcp-vs-api
- MCP vs. APIs: Why You Need Both for AI Applications - Tanzu - https://blogs.vmware.com/tanzu/mcp-vs-apis-why-you-need-both-for-ai-applications
- MCP Explained: The Model Context Protocol in 2026 - https://nicchin.com/blog/model-context-protocol-mcp-guide
- Model Context Protocol (MCP): A comprehensive introduction for developers - https://stytch.com/blog/model-context-protocol-introduction
- Medium - https://medium.com/@sakthivel-viswanathan/model-context-protocol-mcp-an-api-developers-guide-to-the-future-of-llm-integration-e4af1b259fae
- Debug MCP Server with MCP Inspector and Log Files | Karthik K.K posted on the topic | LinkedIn - https://www.linkedin.com/posts/karthikkk_debug-mcp-server-like-a-pro-with-mcp-inspector-activity-7308700400134602753-UhGX

---

**Sources:**
- Multi-Server MCP Langgraph Agent | Innovation Lab Resources - https://innovationlab.fetch.ai/resources/docs/1.0.4/examples/mcp-integration/multi-server-agent-example
- model-context-protocol-resources/guides/mcp-client-development-guide.md at main · cyanheads/model-context-protocol-resources · GitHub - https://github.com/cyanheads/model-context-protocol-resources/blob/main/guides/mcp-client-development-guide.md
- MCP 101: Understanding the Model Context Protocol - https://www.itential.com/resource/blog/mcp-101-understanding-the-model-context-protocol
- What is MCP? The Universal Connector for AI Explained - Backslash - https://www.backslash.security/blog/what-is-mcp-model-context-protocol
- Medium - https://guyernest.medium.com/it-managers-strategic-guide-to-mcp-a30918111dbe
- mcp-server-server MCP Server | MCP Server Finder - https://www.mcpserverfinder.com/servers/rgarcia/mcp-server-server
- MCP Explained Simply — What It Is and Why It Exists - https://www.youtube.com/watch?v=oblaHqULUHk
- Medium - https://medium.com/@amolkavitkar/building-an-advanced-ai-agent-a-step-by-step-guide-to-integrating-mcp-servers-with-langgraph-ff5f1d9db6e6
- Model Context Protocol (MCP): A comprehensive introduction for developers - https://stytch.com/blog/model-context-protocol-introduction
- Model Context Protocol strategies on AWS - AWS Prescriptive Guidance - https://docs.aws.amazon.com/prescriptive-guidance/latest/mcp-strategies/introduction.html
- What Is MCP? Understanding the Model Context Protocol for Enterprise AI - https://12thwonder.com/post/what-is-mcp-understanding-the-model-context-protocol-for-enterprise-ai
- Build an MCP server - https://modelcontextprotocol.io/docs/2026-07-28/develop/build-server
- The Future of MCP: Open Standard or Quiet Recentralization? - https://www.linkedin.com/pulse/future-mcp-open-standard-quiet-recentralization-%C3%B6nder-altinbilek-t4onf
- tes-mcp-server MCP Server - MCP Server - https://mcprepository.com/Traia-IO/tes-mcp-server-mcp-server
- AWS Prescriptive Guidance - Model Context Protocol strategies ... - https://docs.aws.amazon.com/prescriptive-guidance/latest/mcp-strategies/mcp-strategies.pdf
- Open-source vs. enterprise solutions - Model Context Protocol (MCP) for Leaders: Architecting Context-Driven AI Video Tutorial | LinkedIn Learning, formerly Lynda.com - https://www.linkedin.com/learning/model-context-protocol-mcp-for-leaders-architecting-context-driven-ai/open-source-vs-enterprise-solutions
- MCP Server Implementation | Appunite - https://appunite.com/main-services/mcp-server-implementation
- Custom MCP Server Implementation | Arindam200/awesome-ai-apps | Zread - https://zread.ai/Arindam200/awesome-ai-apps/15-custom-mcp-server-implementation
- Medium - https://medium.com/@designworks2005/model-context-protocol-anthropic-mcp-from-a-product-design-development-software-architecture-3c815c7562bb
- Best Practices - Model Context Protocol - Best Practice - https://mcp-best-practice.github.io/mcp-best-practice/best-practice
- Introducing the Model Context Protocol \ Anthropic - https://www.anthropic.com/news/model-context-protocol
- MCP Servers for LLMs: Optimize AI Workloads Performance & Scalability - https://www.synlabs.io/post/mcp-servers-for-llms-optimizing-performance-and-scalability-in-ai-workloads
- A Deep Dive into LLM MCP On-Premise | by Daniel Chernenkov | Medium - https://blog.danielckv.com/unlocking-your-local-llms-a-deep-dive-into-mcp-on-premise-f8def899520c
- What is MCP (Model Context Protocol)? - by Paolo Perrone - https://theaiengineer.substack.com/p/what-is-mcp
- How to build an MCP server from scratch (2026 guide) | Composio - https://composio.dev/content/mcp-server-step-by-step-guide-to-building-from-scrtch
- demo-mcp-server-client-implementation - MCP server based on Node.js, standardized API, integrated implementation of custom data storage - https://mcp.aibase.com/server/1916354811078352897
- MCP Server Performance Optimization — Speed & Reduce Latency | MCPHub - https://mcphub.help/articles/mcp-server-performance-optimization-speed-latency
- End-to-End Agents over Graphs with Memgraph’s AI Toolkit, LangGraph & MCP - https://memgraph.com/blog/end-to-end-llm-agents-with-memgraph-langgraph-mcp
- What is the Model Context Protocol (MCP)? - Model Context Protocol - https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro
- Building with MCP and LangGraph - https://www.dailydoseofds.com/model-context-protocol-crash-course-part-9
- What Is MCP in Software Development and Why Does It Matter - https://ssojet.com/blog/what-is-mcp-in-software-development-and-why-does-it-matter
- MCP for Enterprise Architects: Concepts, Cloud Platforms, and Adoption Strategy - https://pub.towardsai.net/mcp-for-enterprise-architects-concepts-cloud-platforms-and-adoption-strategy-6ade6e143acc
- Why MCP apps struggle with enterprise adoption | Future Proof Podcast - https://www.useparagon.com/podcast/why-ai-products-struggle-with-enterprise-adoption
- MCP Enterprise Adoption Guide 2026: Stats, Vendors, Security, guptadeepak.com - https://guptadeepak.com/the-complete-guide-to-model-context-protocol-mcp-enterprise-adoption-market-trends-and-implementation-strategies
- How to Build a Multi-Agent AI System with LangGraph, MCP, and A2A [Full Book] - https://www.freecodecamp.org/news/how-to-build-a-multi-agent-ai-system-with-langgraph-mcp-and-a2a-full-book
- State of MCP 2026 | MCP Institute - https://mcp.institute/research/state-of-mcp-2026
- MCP: A Smarter Way to Connect AI to Tools and Data | Teradata - https://www.teradata.com/insights/ai-and-machine-learning/model-context-protocol-mcp
- Supercharge Your LLM Applications with Model Context Protocol (MCP) - https://www.danvega.dev/blog/model-context-protocol-introduction
- Build an End-to-End Multi-Agent AI System with LangGraph, MCP, Supervisor, Guardrails Safety & HITL - https://www.youtube.com/watch?v=BM39OouLNsM
- Model Context Protocol - https://en.wikipedia.org/wiki/Model_Context_Protocol
- Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions - https://arxiv.org/html/2503.23278v3
- MCP Explained: The Open Protocol Ending AI Vendor Lock-In - https://www.youtube.com/watch?v=8jQMYeH5VM8
- MCP Explained: The Model Context Protocol in 2026 - https://nicchin.com/blog/model-context-protocol-mcp-guide
- Enterprise Challenges With MCP Adoption | Solo.io - https://www.solo.io/blog/enterprise-challenges-with-mcp-adoption
- What is Model Context Protocol (MCP)? A guide | Google Cloud - https://cloud.google.com/discover/what-is-model-context-protocol
- Using MCP with LangGraph agents - https://www.youtube.com/watch?v=OX89LkTvNKQ

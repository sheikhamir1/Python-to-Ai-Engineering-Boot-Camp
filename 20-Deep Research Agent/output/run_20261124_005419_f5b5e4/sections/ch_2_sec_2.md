## Protocol Specifications and JSON-RPC

The **Model Context Protocol (MCP)** standardizes protocol-level integration with persistent context management and dynamic capability discovery. Client-server communication in the Model Context Protocol is **bidirectional and message-driven** using `JSON-RPC 2.0` over the transport layer [^68].

---

### Foundations of JSON-RPC 2.0 in MCP

MCP solves integration hurdles by acting as a **universal adapter**, defining a common language built on `JSON-RPC 2.0` that **LLMs** can use to request data or trigger actions from any external service [^14]. Client and server communicate using the `JSON-RPC 2.0` messages [^54], providing machine-readable discovery through the transport layer [^66].

> The protocol itself uses `JSON-RPC 2.0`. The protocol operates on `JSON-RPC 2.0`. [^15]

The specification defines authoritative protocol requirements, based on the **TypeScript schema** in `schema.ts` [^56]. **MCP server implementations** use `JSON-RPC 2.0` methods and notifications [^64].

#### Example Request Structure
Here's a simple example of a **JSON-RPC request**:

```json
{"jsonrpc":"2.0", "id": 1, "method": "initialize", "params":{"clientVersion":"1.0.0"}}
``` [^21]

---

### Transport Mechanisms

When running the server, developers may set the transport mechanism depending on execution environments, whether handling local container isolation or production web-based environments.

- `stdio`: Standard input/output communication requiring direct container attachment [^77]. The primary transport mechanism for MCP servers is `stdio`, i.e., in your **MCP client program** you need to spawn a new process for the **MCP server** you want to use [^22]. It is ideal for local development and testing [^60].
- `SSE` (**Server-Sent Events**): **HTTP-based** streaming protocol [^78].
- `StreamableHTTP`: Custom streamable HTTP protocol designed for MCP [^79]. While running the server, you may set transport to `stdio` for standard input/output or `HTTP` and specify a host and port, or specify **StreamableHTTP** that can stream the output [^16]. 
- **Custom Transports**: Built for specialized networking requirements [^62], such as exposing an existing **MCP server** via **WebSockets** using wrapper programs:
  ```typescript
  const transport = new WebSocketClientTransport(new URL("ws://localhost:3001")); 
  const client = new Client({ 
    name: "example-client", 
    version: "1.0.0", 
  }, { 
    capabilities: {}, 
  }); 
  await client.connect(transport);
  ``` [^26]

---

### Handshakes and Capability Negotiation

Communication between the client and server relies on structured messaging and initialization sequences. When the client connects to the server, the server doesn't just respond with data:

> Instead, it advertises what capabilities it supports, what resources exist, what actions can be taken, and what inputs are required. [^1]

The sequence flows through distinct phases:
1. **Request Initiation**: The process begins when an **MCP Host application**, via its integrated **MCP Client**, needs external context or needs to perform an action [^47]. It formulates and sends a `JSON-RPC` request to a specific, connected **MCP Server** [^47].
2. **Negotiation (Capability Discovery)**: Upon establishing a connection, an important negotiation phase occurs where the client and server exchange information about their capabilities and supported protocol versions [^48]. The MCP `initialize` handshake includes an `instructions` field – a block of text that tells Claude the recommended workflow before any tools are called [^20].
3. **Schema Exchange**: The server responds with **JSON Schema** definitions for tools, resources, and prompts [^32].

---

### Stateful Communication and Streaming Semantics

MCP implementations support **bidirectional, stateful communication** with streaming semantics [^4]. Unlike traditional REST architectures, session parameters persist across operations:

- **Stateful Sessions**: With MCP, the protocol session is stateful [^8]. Instead of stateless requests, MCP maintains sessions that remember context across multiple operations [^101]. Applications that talk to the MCP server can keep prior tool results in context for the LLM [^9].
- **Streaming & Progress Tracking**: For long-running operations, MCP servers can stream partial results so AI agents make intermediate decisions, fork workflows, or request human input when needed [^7]. Standardized **Progress Tracking** handles long-running operations [^44], alongside **Cancellation support** [^45] and **structured Error Reporting** [^46].
- **Notifications**: MCP enables bi-directional communication channels, allowing not only model-to-tool requests but also tool-initiated events and notifications back to the host [^90].

| Feature | Traditional REST APIs | Model Context Protocol (MCP) |
| :--- | :--- | :--- |
| **Session State** | Stateless | Persistent, stateful sessions at protocol level [^8], [^101] |
| **Communication Pattern** | Unidirectional request-response | Bidirectional, message-driven with streaming [^4], [^68] |
| **Capability Discovery** | Manual documentation / OpenAPI parsing | Dynamic runtime negotiation and schema exchange [^32], [^48], [^67] |
| **Long-running Operations** | Polling or Webhooks required | Native streaming of partial results and progress [^7], [^65] |

---

### Sources:
- What is MCP? The Universal Connector for AI Explained - Backslash - https://www.backslash.security/blog/what-is-mcp-model-context-protocol
- Build and Ship Any MCP Server in MINUTES (Full Guide) - https://www.youtube.com/watch?v=Zw3sfAIpeH8&vl=en
- The future of MCP: 2026 roadmap, enterprise adoption, and what comes next - https://toloka.ai/blog/the-future-of-mcp-enterprise-adoption
- How Model Context Protocol (MCP) actually works - https://www.youtube.com/watch?v=cGuyrANVi4A
- Model Context Protocol (MCP) - https://www.nsa.gov/Portals/75/documents/Cybersecurity/CSI_MCP_SECURITY.pdf
- What is MCP? Model Context Protocol for Enterprise Planning - https://www.pigment.com/blog/what-is-mcp-model-context-protocol
- Introducing the Model Context Protocol \ Anthropic - https://www.anthropic.com/news/model-context-protocol
- What's Next? Open Standardization of Distributed Intelligence | MCP Future - https://www.digitalkin.com/learn/future-mcp-agentic-web
- Everything your team needs to know about MCP in 2026 — WorkOS - https://workos.com/blog/everything-your-team-needs-to-know-about-mcp-in-2026
- The Future of MCP — David Soria Parra, Anthropic - https://www.youtube.com/watch?v=v3Fr2JR47KA
- Model Context Protocol (MCP): The New Standard for AI Agents - https://agnt.one/blog/the-model-context-protocol-for-ai-agents
- MCP Explained: The Model Context Protocol in 2026 - https://nicchin.com/blog/model-context-protocol-mcp-guide
- Is MCP the Future of AI Integration? 2026 Roadmap | Knit - https://getknit.dev/blog/the-future-of-mcp-roadmap-enhancements-and-whats-next
- Unlocking Your Local LLMs: A Deep Dive into MCP On-Premise - https://medium.com/@danielckv/unlocking-your-local-llms-a-deep-dive-into-mcp-on-premise-f8def899520c
- MCP Server Performance Optimization — Speed & Reduce Latency | MCPHub - https://mcphub.help/articles/mcp-server-performance-optimization-speed-latency
- MCP vs. APIs: Why You Need Both for AI Applications - Tanzu - https://blogs.vmware.com/tanzu/mcp-vs-apis-why-you-need-both-for-ai-applications
- Model Context Protocol (MCP): A Unified Standard for AI Agents and Tools - https://serpapi.com/blog/model-context-protocol-mcp-a-unified-standard-for-ai-agents-and-tools
- No Dumb Questions: What is an MCP server and why do I care? - Stack Overflow - https://stackoverflow.blog/2026/05/08/no-dumb-questions-mcp
- Medium - https://medium.com/@EleventhHourEnthusiast/model-context-protocol-mcp-landscape-security-threats-and-future-research-directions-488b8d2eade8
- State of MCP 2026 | MCP Institute - https://mcp.institute/research/state-of-mcp-2026
- Model Context Protocol - https://en.wikipedia.org/wiki/Model_Context_Protocol
- The Future of MCP: Open Standard or Quiet Recentralization? - https://www.linkedin.com/pulse/future-mcp-open-standard-quiet-recentralization-%C3%B6nder-altinbilek-t4onf

---

**Sources:**
- MCP 101: Understanding the Model Context Protocol - https://www.itential.com/resource/blog/mcp-101-understanding-the-model-context-protocol
- Model Context Protocol (MCP): Understanding security risks and controls - https://www.redhat.com/en/blog/model-context-protocol-mcp-understanding-security-risks-and-controls
- What is MCP? The Universal Connector for AI Explained - Backslash - https://www.backslash.security/blog/what-is-mcp-model-context-protocol
- MCP Security Best Practices for Enterprise Deployments (2026) - https://stacklok.com/blog/mcp-security-best-practices-what-every-enterprise-team-needs-to-know-in-2026
- mcp-server-server MCP Server | MCP Server Finder - https://www.mcpserverfinder.com/servers/rgarcia/mcp-server-server
- MCP Explained Simply — What It Is and Why It Exists - https://www.youtube.com/watch?v=oblaHqULUHk
- Model Context Protocol (MCP): A comprehensive introduction for developers - https://stytch.com/blog/model-context-protocol-introduction
- Medium - https://medium.com/@sakthivel-viswanathan/model-context-protocol-mcp-an-api-developers-guide-to-the-future-of-llm-integration-e4af1b259fae
- The future of MCP: 2026 roadmap, enterprise adoption, and what comes next - https://toloka.ai/blog/the-future-of-mcp-enterprise-adoption
- How Model Context Protocol (MCP) actually works - https://www.youtube.com/watch?v=cGuyrANVi4A
- MCP server performance: Transport protocol matters - Stacklok - https://stacklok.com/blog/mcp-server-performance-transport-protocol-matters
- Model Context Protocol (MCP) - https://www.nsa.gov/Portals/75/documents/Cybersecurity/CSI_MCP_SECURITY.pdf
- MCP vs API - https://www.apideck.com/blog/mcp-vs-api
- MCP Server: Design and Implementation - https://cran.r-project.org/web/packages/brightspaceR/vignettes/mcp-server-design.html
- mcp-server-server MCP Server | MCP Server Finder - https://mcpserverfinder.com/servers/rgarcia/mcp-server-server
- Medium - https://medium.com/@designworks2005/model-context-protocol-anthropic-mcp-from-a-product-design-development-software-architecture-3c815c7562bb
- What's Next? Open Standardization of Distributed Intelligence | MCP Future - https://www.digitalkin.com/learn/future-mcp-agentic-web
- Mastering the Model Context Protocol (MCP): A Comprehensive Guide - DEV Community - https://dev.to/gaw/mastering-the-model-context-protocol-mcp-a-comprehensive-guide-4m20
- Debug MCP Server with MCP Inspector and Log Files | Karthik K.K posted on the topic | LinkedIn - https://www.linkedin.com/posts/karthikkk_debug-mcp-server-like-a-pro-with-mcp-inspector-activity-7308700400134602753-UhGX
- MCP Servers for LLMs: Optimize AI Workloads Performance & Scalability - https://www.synlabs.io/post/mcp-servers-for-llms-optimizing-performance-and-scalability-in-ai-workloads
- Model Context Protocol (MCP): The New Standard for AI Agents - https://agnt.one/blog/the-model-context-protocol-for-ai-agents
- Debug MCP Tool Calls: 5-Stage Troubleshooting Guide - https://www.betterclaw.io/blog/debug-mcp-tool-calls
- A Deep Dive into LLM MCP On-Premise | by Daniel Chernenkov | Medium - https://blog.danielckv.com/unlocking-your-local-llms-a-deep-dive-into-mcp-on-premise-f8def899520c
- What is an MCP client and how does it fit into the MCP protocol? - https://www.k2view.com/blog/mcp-client
- Agentic MCP Security Best Practices Guide – Lab Space - https://labs.cloudsecurityalliance.org/agentic/agentic-mcp-security-best-practices-v1
- What is MCP (Model Context Protocol)? - by Paolo Perrone - https://theaiengineer.substack.com/p/what-is-mcp
- MCP Adoption Challenges: Enterprise Risks and Barriers - Palo Alto Networks - https://www.paloaltonetworks.com/cyberpedia/mcp-enterprise-adoption-challenges
- Custom MCP Transport Implementation - Stainless MCP Portal - https://www.stainless.com/mcp/custom-mcp-transport-implementation
- What is the Model Context Protocol (MCP)? | Databricks - https://www.databricks.com/blog/what-is-model-context-protocol
- Specification - Model Context Protocol - https://modelcontextprotocol.io/specification/2026-07-28
- MCP Tutorial: Build Your First MCP Server and Client from Scratch (Free Labs) - https://www.youtube.com/watch?v=RhTiAOGwbYE
- Model Context Protocol: Security Risks & Mitigations | SOC Prime - https://socprime.com/blog/mcp-security-risks-and-mitigations
- Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions - https://arxiv.org/html/2503.23278v3
- Model Context Protocol - https://en.wikipedia.org/wiki/Model_Context_Protocol

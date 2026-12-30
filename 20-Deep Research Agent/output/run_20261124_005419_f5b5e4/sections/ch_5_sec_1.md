## Security Risks and Vulnerabilities

While the Model Context Protocol improves LLM capabilities by connecting them to outside systems, it also can open up important security considerations [^11]. The central conclusion of this analysis is that MCP security requires defense in depth: no single control is sufficient [^47].

### Landscape of Security Risks and Vulnerabilities

As MCP implementations are emerging, some of the critical design and operational issues are being exposed in real-world deployments [^30]. The decentralized nature of MCP development... creates opportunities for security vulnerabilities that require management [^22], spanning the server lifecycle [^21]. As stated in the official documentation, using MCPs poses security risks, not only when they are exposed on the Internet, but also when they are run locally on a PC or in private network [^16].

> The central conclusion of this analysis is that MCP security requires defense in depth: no single control is sufficient [^47]

---

### Empirical Findings on Common Vulnerabilities

Security assessments of emerging implementations demonstrate severe baseline vulnerabilities across tested codebases. For example, **Equixly's security assessment found command injection vulnerabilities in 43 percent of tested MCP implementations** [^25].

| Vulnerability Type | Prevalence / Finding |
| :--- | :--- |
| **Command Injection** | **43 percent** of tested MCP implementations [^25] |
| **Server-Side Request Forgery (SSRF)** | **30 percent** vulnerable to server-side request forgery attacks [^26] |
| **Arbitrary File Access** | **22 percent** allowing arbitrary file access [^27] |

Open source MCP agents were observed exposing sensitive MCP server data after unsanitized tool parameters, passed via malformed [^34] text, causing critical data leaks.

---

### Injection Techniques and Serialization Risks

Serialized content including comments or prompts may open a path for injection techniques because it can include executable code or embedded model calls [^28]. This problem echoes well-known serialization risks (e.g., **OWASP A08/2017**), with some newer implications for the application-level protocol that could embed content for natural language [^1]. 

- This is especially problematic if deserialization occurs in a permissive way without strong isolation between code and other text (e.g., data and comments) [^29].
- DPoP tightens transport-level auth, but prompt injection, confused-deputy, and over-broad tool scoping are still separate threat classes to defend [^19].
- The **Merge MCP server** addresses prompt injection vulnerabilities and authentication inconsistencies that plague standard MCP implementations [^23].

---

### Over-Privileged Access and Shared Credentials

Permission bugs are the highest-risk MCP failures because an agent can act quickly [^3]. The biggest risk is over-privileged access combined with no audit trail [^43]. 

- A default MCP setup often uses shared credentials and no container isolation, which means a single compromised server can reach all connected systems, and there is no log to reconstruct what happened [^44].
- Fixing these two issues should be the first priority for any production deployment [^45].
- A human tester might read a file accidentally. An agent can read 200 files, summarize them, and paste secrets into a ticket before anyone notices [^4].

> That gap is where breaches happen [^46].

---

### Enterprise Mitigation and Best Practices

To combat these threats, organizations must move away from raw setups and implement strict controls. Avoid raw MCP or self-managed setups for sensitive workloads unless you have dedicated security engineering resources [^24]. 

- Prioritize Security: Don't repeat the mistakes of early web development [^35].
- Follow Best Practices: **Human-in-the-loop**, **least privilege**, **input validation** [^36].
- Prioritize Security: The protocol is young; security maturity lags functionality [^37].
- Validate server responses [^7].
- Be cautious with tool permissions [^8].
- Always run MCP servers in controlled environments with appropriate access controls [^10].
- Additionally, you must also validate the Origin header to prevent DNS rebinding attacks [^17].

As an example of implementing security best practices. So we're validating our SQL query. And I'll show you what that looks like. We're looking for dangerous patterns and we're failing the tool call if we find any of these [^2]. All the inputs and outputs need to be checked, as every model-driven request is considered untrusted until proven otherwise [^40].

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

---

**Sources:**
- MCP Roadmap 2026: 5 Priorities Explained | explainx.ai Blog - https://explainx.ai/blog/the-new-mcp-roadmap-2026
- MCP Security Best Practices for Enterprise Deployments (2026) - https://stacklok.com/blog/mcp-security-best-practices-what-every-enterprise-team-needs-to-know-in-2026
- MCP Transport: Architecture, Boundaries, and Failure Modes - https://www.pgedge.com/blog/mcp-transport-architecture-boundaries-and-failure-modes
- 3-Hello MCP: Debugging and Testing - https://medium.com/@alessandro.a.pagliaro/hello-mcp-debugging-and-testing-f1da3b0e9288
- Model Context Protocol (MCP): A comprehensive introduction for developers - https://stytch.com/blog/model-context-protocol-introduction
- Build and Ship Any MCP Server in MINUTES (Full Guide) - https://www.youtube.com/watch?v=Zw3sfAIpeH8&vl=en
- What Is MCP? Understanding the Model Context Protocol for Enterprise AI - https://12thwonder.com/post/what-is-mcp-understanding-the-model-context-protocol-for-enterprise-ai
- Model Context Protocol (MCP) - https://www.nsa.gov/Portals/75/documents/Cybersecurity/CSI_MCP_SECURITY.pdf
- Mastering the Model Context Protocol (MCP): A Comprehensive Guide - DEV Community - https://dev.to/gaw/mastering-the-model-context-protocol-mcp-a-comprehensive-guide-4m20
- MCP Server Regression Testing for QA Teams | ScrollTest - https://scrolltest.com/mcp-server-regression-testing
- Securing Model Context Protocol for Mass Enterprise Adoption | Mirantis - https://www.mirantis.com/blog/securing-model-context-protocol-for-mass-enterprise-adoption
- What is an MCP client and how does it fit into the MCP protocol? - https://www.k2view.com/blog/mcp-client
- MCP Gartner insights for 2025 - https://www.k2view.com/blog/mcp-gartner
- Agentic MCP Security Best Practices Guide – Lab Space - https://labs.cloudsecurityalliance.org/agentic/agentic-mcp-security-best-practices-v1
- 6 Model Context Protocol alternatives to consider in 2026 - https://www.merge.dev/blog/model-context-protocol-alternatives
- MCP Enterprise Adoption Guide 2026: Stats, Vendors, Security, guptadeepak.com - https://guptadeepak.com/the-complete-guide-to-model-context-protocol-mcp-enterprise-adoption-market-trends-and-implementation-strategies
- Medium - https://medium.com/@EleventhHourEnthusiast/model-context-protocol-mcp-landscape-security-threats-and-future-research-directions-488b8d2eade8
- Specification - Model Context Protocol - https://modelcontextprotocol.io/specification/2026-07-28
- Supercharge Your LLM Applications with Model Context Protocol (MCP) - https://www.danvega.dev/blog/model-context-protocol-introduction
- Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions - https://arxiv.org/html/2503.23278v3
- Build an MCP client - Model Context Protocol - https://modelcontextprotocol.io/docs/2026-07-28/develop/build-client
- What Is MCP in Software Development and Why Does It Matter - https://ssojet.com/blog/what-is-mcp-in-software-development-and-why-does-it-matter
- What is Model Context Protocol (MCP)? A guide | Google Cloud - https://cloud.google.com/discover/what-is-model-context-protocol

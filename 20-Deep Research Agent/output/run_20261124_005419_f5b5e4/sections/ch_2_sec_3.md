## Core Primitives: Tools, Resources, and Prompts

The **Model Context Protocol (MCP)** establishes its foundational mechanics through three core primitives: read-only resources, executable tools with side effects, and reusable prompt templates. Each connected MCP server publishes a capability surface of named resources, callable tools, prompts, and notification hooks, allowing AI applications to discover and invoke them in a uniform manner without requiring prior hardcoding or platform-specific adapters [^4, ^56].

---

### Core Primitives Architecture and Overview

MCP servers expose their capabilities through three fundamental types of primitives: **resources**, **tools**, and **prompts** [^54]. Each server provides one or more tools or resources, turning local files, Git repositories, APIs, databases, prompts, and enterprise tools into agent-accessible surfaces [^17, ^48].

> The Server exposes a specific tool or data source through three primitives: **Resources**, **Tools**, and **Prompts**. [^43]

| Primitive Type | Primary Purpose | Examples | Nature of Interaction |
| :--- | :--- | :--- | :--- |
| **Resources** | Passive retrieval of information to inform text generation | Documents, database rows, files, pipeline outputs, logs | Read-only information retrieval |
| **Tools** | Active interaction and execution of tasks in external systems | API calls, calculations, writing data, deploying infrastructure | Executable functions with side effects |
| **Prompts** | Reusable templates and workflows for common tasks | Summarize activity, standup reports, multi-step queries | Standardized communication templates |

---

### Read-Only Resources

**Resources** are data sources provided directly to the AI as context, designed primarily for passive retrieval of information to inform text generation rather than executing actions within external systems [^59, ^63]. With the **Model Context Protocol**, AI models retrieve live records, pipeline outputs, API responses, and files on demand rather than relying solely on cached embeddings or static LLM's training data [^72].

- **Data Accessibility**: Resources may include documents, database rows, files, and pipeline outputs [^5].
- **Granular Context**: Data the model can read includes "The contents of this file", "The latest 50 messages in #engineering", or "The schema of this database" [^11].
- **System Integration**: The client sends requests like list available resources, call this action, or retrieve this data [^1]. Local data sources encompass files, databases, codebases, or local services that an MCP server can access on the user’s machine [^13]. Remote services involve external APIs or cloud services that an MCP server can call, such as Google Sheets, GitHub, Slack, or Postgres hosted in the cloud [^14].

> Resources: Used for read-only information retrieval from databases or data sources, like fetching a stock price or reading a file's content [^7].

---

### Executable Tools with Side Effects

**Tools** are executable functions exposed by servers that perform an action with a "side effect" on an external system, such as making an API call, running a calculation, or writing data to a database [^8, ^18]. This is what enables AI to draft an email, deploy an application, query a database, search the web, or access customer records [^8, ^62].

- **Action Capabilities**: Actions the model can take include “Send a Slack message”, “Create a Jira ticket”, or “Query the database” [^10]. 
- **System Execution**: Executable functions that perform actions include deploying infrastructure, sending emails, and creating tickets [^53]. Invoking functions of different tools like `possql`, `stripe`, and `slack` happen all through the MCP server [^44].
- **Unified Discovery and Execution**: Unlike REST/GraphQL, MCP standardizes how AI models discover and invoke tools via `tools/list` and `tools/call` JSON-RPC methods [^71].

#### The Tool Execution Lifecycle
The execution of tools follows a precise multi-turn interaction cycle:
1. **List available tools**: The client gets the list of available tools from the server [^21, ^22].
2. **Context Attachment**: Your query is sent to Claude along with tool descriptions [^23].
3. **Model Selection**: Claude decides which tools (if any) to use [^24]. Tool Selection involves the LLM analyzing available tools and selecting the appropriate one [^35].
4. **Execution**: The LLM calls the tool via the MCP client with structured parameters [^36]. The client executes every requested tool call through the server [^25].
5. **Server Processing**: The MCP server executes the function and returns the result in a structured JSON response [^31]. The server executes the logic and returns structured results [^37].
6. **Feedback Loop**: The assistant turn and all tool results go back to Claude in one request, with the tools attached again [^26]. Claude either requests more tools (the loop allows up to `MAX_TOOL_TURNS` rounds) or provides a natural language response [^27].
7. **Integration**: The LLM interprets the results and presents them to the user [^38], and the response is displayed to you [^28].

---

### Reusable Prompt Templates

**Prompts** are pre-defined templates for LLM interactions and reusable templates that standardize common LLM-server communication patterns, helping users accomplish specific tasks without writing complex prompts from scratch [^9, ^20, ^64].

- **Standardized Workflows**: Pre-packaged instructions for common tasks associated with the system the MCP provides access to [^52].
- **Workflow Combination**: Reusable templates that combine tools and resources for common workflows, such as "Summarize today’s Slack activity and create a standup report" [^12].
- **Parameterization**: Pre-defined prompt templates featuring distinct parameters for flexible instantiation [^41].

---

### Implementation Examples and Operational Workflows

Advanced implementations utilize all three primitives in structured sequences. For instance, data analysis servers outline clear operational flows:
- `1. Use list_datasets or search_datasets to discover data` [^15]
- `2. Use describe_dataset to understand columns and distributions` [^15]
- `3. Use get_data_summary with filter_by/group_by for quick stats` [^15]
- `4. Use execute_r for custom analysis` [^15]

Additionally, instructions incorporate performance guidelines, Chart.js HTML patterns, available packages (`dplyr`, `tidyr`, `ggplot2`, `lubridate`, `scales`), and specific framework constraints like date axis considerations for `ggplot2` [^16]. Different MCP servers connect agents to many distinct tools and data sources, supporting enterprise-grade multi-agent architectures [^3].

---

**Sources:**
- How Model Context Protocol (MCP) actually works - https://www.youtube.com/watch?v=cGuyrANVi4A
- LangGraph & MCP Are the Future of Multi-Agent AI Orchestration - https://healthark.ai/orchestrating-multi-agent-systems-with-lang-graph-mcp
- Using MCP with LangGraph agents - https://www.youtube.com/watch?v=OX89LkTvNKQ
- What is the Model Context Protocol (MCP)? | Databricks - https://www.databricks.com/blog/what-is-model-context-protocol
- LangGraph overview - Docs by LangChain - https://docs.langchain.com/oss/python/langgraph/overview
- What is MCP? The Universal Connector for AI Explained - Backslash - https://www.backslash.security/blog/what-is-mcp-model-context-protocol
- What is MCP (Model Context Protocol)? - by Paolo Perrone - https://theaiengineer.substack.com/p/what-is-mcp
- How to build an MCP server from scratch (2026 guide) | Composio - https://composio.dev/content/mcp-server-step-by-step-guide-to-building-from-scrtch
- MCP Server: Design and Implementation - https://cran.r-project.org/web/packages/brightspaceR/vignettes/mcp-server-design.html
- MCP Server Regression Testing for QA Teams | ScrollTest - https://scrolltest.com/mcp-server-regression-testing
- model-context-protocol-resources/guides/mcp-client-development-guide.md at main · cyanheads/model-context-protocol-resources · GitHub - https://github.com/cyanheads/model-context-protocol-resources/blob/main/guides/mcp-client-development-guide.md
- Build an MCP client - Model Context Protocol - https://modelcontextprotocol.io/docs/2026-07-28/develop/build-client
- Medium - https://medium.com/@sakthivel-viswanathan/model-context-protocol-mcp-an-api-developers-guide-to-the-future-of-llm-integration-e4af1b259fae
- Model Context Protocol (MCP): A comprehensive introduction for developers - https://stytch.com/blog/model-context-protocol-introduction
- Mastering the Model Context Protocol (MCP): A Comprehensive Guide - DEV Community - https://dev.to/gaw/mastering-the-model-context-protocol-mcp-a-comprehensive-guide-4m20
- What is Model Context Protocol (MCP)? A guide | Google Cloud - https://cloud.google.com/discover/what-is-model-context-protocol
- MCP Explained Simply — What It Is and Why It Exists - https://www.youtube.com/watch?v=oblaHqULUHk
- What is an MCP client and how does it fit into the MCP protocol? - https://www.k2view.com/blog/mcp-client
- Model Context Protocol - https://en.wikipedia.org/wiki/Model_Context_Protocol
- Specification - Model Context Protocol - https://modelcontextprotocol.io/specification/2026-07-28
- MCP 101: Understanding the Model Context Protocol - https://www.itential.com/resource/blog/mcp-101-understanding-the-model-context-protocol
- Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions - https://arxiv.org/html/2503.23278v3
- MCP Explained: The Open Protocol Ending AI Vendor Lock-In - https://www.youtube.com/watch?v=8jQMYeH5VM8
- MCP vs. APIs: Why You Need Both for AI Applications - Tanzu - https://blogs.vmware.com/tanzu/mcp-vs-apis-why-you-need-both-for-ai-applications
- Agentic MCP Security Best Practices Guide – Lab Space - https://labs.cloudsecurityalliance.org/agentic/agentic-mcp-security-best-practices-v1
- Introducing the Model Context Protocol \ Anthropic - https://www.anthropic.com/news/model-context-protocol
- Model Context Protocol (MCP): A Unified Standard for AI Agents and Tools - https://serpapi.com/blog/model-context-protocol-mcp-a-unified-standard-for-ai-agents-and-tools
- Medium - https://medium.com/@designworks2005/model-context-protocol-anthropic-mcp-from-a-product-design-development-software-architecture-3c815c7562bb

---

**Sources:**
- MCP Server Regression Testing for QA Teams | ScrollTest - https://scrolltest.com/mcp-server-regression-testing
- MCP Server: Design and Implementation - https://cran.r-project.org/web/packages/brightspaceR/vignettes/mcp-server-design.html
- Build an MCP client - Model Context Protocol - https://modelcontextprotocol.io/docs/2026-07-28/develop/build-client
- Model Context Protocol - https://en.wikipedia.org/wiki/Model_Context_Protocol
- Model Context Protocol (MCP): A Unified Standard for AI Agents and Tools - https://serpapi.com/blog/model-context-protocol-mcp-a-unified-standard-for-ai-agents-and-tools
- Mastering the Model Context Protocol (MCP): A Comprehensive Guide - DEV Community - https://dev.to/gaw/mastering-the-model-context-protocol-mcp-a-comprehensive-guide-4m20
- Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions - https://arxiv.org/html/2503.23278v3
- What is Model Context Protocol (MCP)? A guide | Google Cloud - https://cloud.google.com/discover/what-is-model-context-protocol
- What is an MCP client and how does it fit into the MCP protocol? - https://www.k2view.com/blog/mcp-client
- Specification - Model Context Protocol - https://modelcontextprotocol.io/specification/2026-07-28
- MCP Explained: The Open Protocol Ending AI Vendor Lock-In - https://www.youtube.com/watch?v=8jQMYeH5VM8
- MCP vs. APIs: Why You Need Both for AI Applications - Tanzu - https://blogs.vmware.com/tanzu/mcp-vs-apis-why-you-need-both-for-ai-applications
- What is MCP? The Universal Connector for AI Explained - Backslash - https://www.backslash.security/blog/what-is-mcp-model-context-protocol
- model-context-protocol-resources/guides/mcp-client-development-guide.md at main · cyanheads/model-context-protocol-resources · GitHub - https://github.com/cyanheads/model-context-protocol-resources/blob/main/guides/mcp-client-development-guide.md
- Introducing the Model Context Protocol \ Anthropic - https://www.anthropic.com/news/model-context-protocol
- MCP vs API: When to Use Each (and Why You Need Both) - https://www.mitiga.io/blog/mcp-vs-api
- What is MCP (Model Context Protocol)? - by Paolo Perrone - https://theaiengineer.substack.com/p/what-is-mcp
- Medium - https://medium.com/@sakthivel-viswanathan/model-context-protocol-mcp-an-api-developers-guide-to-the-future-of-llm-integration-e4af1b259fae
- What is the Model Context Protocol (MCP)? | Databricks - https://www.databricks.com/blog/what-is-model-context-protocol
- MCP Security Best Practices for Enterprise Deployments (2026) - https://stacklok.com/blog/mcp-security-best-practices-what-every-enterprise-team-needs-to-know-in-2026
- MCP Explained Simply — What It Is and Why It Exists - https://www.youtube.com/watch?v=oblaHqULUHk
- Agentic MCP Security Best Practices Guide – Lab Space - https://labs.cloudsecurityalliance.org/agentic/agentic-mcp-security-best-practices-v1
- LangGraph overview - Docs by LangChain - https://docs.langchain.com/oss/python/langgraph/overview
- How Model Context Protocol (MCP) actually works - https://www.youtube.com/watch?v=cGuyrANVi4A
- Model Context Protocol (MCP): A comprehensive introduction for developers - https://stytch.com/blog/model-context-protocol-introduction
- MCP 101: Understanding the Model Context Protocol - https://www.itential.com/resource/blog/mcp-101-understanding-the-model-context-protocol
- Medium - https://medium.com/@designworks2005/model-context-protocol-anthropic-mcp-from-a-product-design-development-software-architecture-3c815c7562bb
- Using MCP with LangGraph agents - https://www.youtube.com/watch?v=OX89LkTvNKQ
- LangGraph & MCP Are the Future of Multi-Agent AI Orchestration - https://healthark.ai/orchestrating-multi-agent-systems-with-lang-graph-mcp
- How to build an MCP server from scratch (2026 guide) | Composio - https://composio.dev/content/mcp-server-step-by-step-guide-to-building-from-scrtch

# Phase 1.1 — Understanding MCP Servers

> Protocol version: 2026-07-28

---

## 1. What is an MCP server?

An **MCP server** is a program that exposes specific capabilities to AI applications through standardized protocol interfaces.

Common examples: filesystem server (document access), database server (queries), GitHub server (code management), Slack server (team comms), calendar server (scheduling).

Servers provide functionality through **three building blocks**:

| Feature       | What it is                                  | Who controls it | Example                                                    |
| ------------- | ------------------------------------------- | --------------- | ---------------------------------------------------------- |
| **Tools**     | Functions the LLM can actively call         | **Model**       | Search flights, send messages, create calendar events      |
| **Resources** | Passive, read-only data sources for context | **Application** | Retrieve documents, access knowledge bases, read calendars |
| **Prompts**   | Pre-built instruction templates             | **User**        | Plan a vacation, summarize meetings, draft an email        |

### Visual: control model

```mermaid
flowchart LR
    subgraph Server["MCP Server"]
        T[Tools]
        R[Resources]
        P[Prompts]
    end
    M[Model / LLM] -->|decides when to call| T
    A[Host Application] -->|decides what context to load| R
    U[User] -->|explicitly invokes| P
```

---

## 2. Tools

Tools enable AI models to **perform actions**. Each tool defines a specific operation with typed inputs and outputs. The model requests tool execution based on context. Tools may require user consent prior to execution (human oversight).

### How tools work

- Schema-defined interfaces using **JSON Schema** for validation.
- Each tool performs a single operation with clearly defined inputs/outputs.
- MCP ops: `tools/list` (discover), `tools/call` (execute).

### Example tool definition

```json
{
  "name": "searchFlights",
  "description": "Search for available flights",
  "inputSchema": {
    "type": "object",
    "properties": {
      "origin": { "type": "string", "description": "Departure city" },
      "destination": { "type": "string", "description": "Arrival city" },
      "date": {
        "type": "string",
        "format": "date",
        "description": "Travel date"
      }
    },
    "required": ["origin", "destination", "date"]
  }
}
```

### Visual: tool call lifecycle

```mermaid
sequenceDiagram
    participant LLM
    participant Host
    participant Server
    LLM->>Host: I want to call searchFlights(...)
    Host->>User: Approve?
    User-->>Host: yes
    Host->>Server: tools/call (searchFlights, args)
    Server-->>Host: result content[]
    Host-->>LLM: tool result
```

### Travel-booking example (multi-tool flow)

1. `searchFlights(origin:"NYC", destination:"Barcelona", date:"2024-06-15")` — queries airlines.
2. `createCalendarEvent(title:"Barcelona Trip", ...)` — blocks dates.
3. `sendEmail(to:"team@work.com", subject:"Out of Office", ...)` — notifies colleagues.

### User interaction / trust & safety

Tools are **model-controlled** (LLM discovers & invokes automatically), but MCP emphasizes human oversight:

- Display available tools in UI; let users enable/disable per interaction.
- Approval dialogs for individual executions.
- Permission settings for pre-approving safe ops.
- Activity logs of all executions + results.

---

## 3. Resources

Resources provide **structured access to information** the AI application can retrieve and pass to the model as context. They are **passive / read-only**.

### How resources work

- Expose data from files, APIs, databases, or any source the AI needs.
- Each resource has a unique **URI** (e.g. `file:///path/to/document.md`) and declares a **MIME type**.
- Two discovery patterns:
  - **Direct resources** — fixed URIs pointing to specific data. E.g. `calendar://events/2024`.
  - **Resource templates** — dynamic URIs with parameters. E.g. `travel://activities/{city}/{category}` → `travel://activities/barcelona/museums`.

### Protocol ops

| Method                     | Purpose                         | Returns                        |
| -------------------------- | ------------------------------- | ------------------------------ |
| `resources/list`           | List available direct resources | Array of resource descriptors  |
| `resources/templates/list` | Discover resource templates     | Array of template definitions  |
| `resources/read`           | Retrieve resource contents      | Resource data + metadata       |
| `subscriptions/listen`     | Monitor resource changes        | Stream of update notifications |

To watch specific resources, client sends `subscriptions/listen` with `resourceSubscriptions` filter listing URIs; server delivers `notifications/resources/updated`.

### Visual: direct vs template resource

```mermaid
flowchart LR
    subgraph Direct["Direct Resource"]
        D1["calendar://events/2024"] --> D2[fixed data for 2024]
    end
    subgraph Template["Resource Template"]
        T1["travel://activities/{city}/{category}"] --> T2["travel://activities/barcelona/museums"]
    end
```

### Resource template examples

```json
{ "uriTemplate": "weather://forecast/{city}/{date}", "name": "weather-forecast",
  "title": "Weather Forecast", "description": "Get weather forecast for any city and date",
  "mimeType": "application/json" }

{ "uriTemplate": "travel://flights/{origin}/{destination}", "name": "flight-search",
  "title": "Flight Search", "description": "Search available flights between cities",
  "mimeType": "application/json" }
```

Templates enable flexible queries; as user types "Par" for city, suggestions like "Paris"/"Park City" can appear.

### Parameter completion

Dynamic resources support completion: typing "Par" for `weather://forecast/{city}` suggests "Paris"/"Park City"; typing "JFK" for `flights://search/{airport}` suggests "JFK - John F. Kennedy International".

### User interaction model

Resources are **application-driven** — the host decides how to retrieve/process/present them. Common patterns: tree/list views, search/filter, automatic context inclusion, manual/bulk selection. The protocol mandates no specific UI.

### Travel example context

Resources provide: `calendar://events/2024` (availability), `file:///Documents/Travel/passport.pdf` (docs), `trips://history/barcelona-2023` (past trips). App retrieves them, decides processing (embeddings/keyword search/raw), and feeds relevant context to the model.

---

## 4. Prompts

Prompts provide **reusable templates**. They let server authors provide parameterized prompts for a domain, or showcase how to best use the MCP server. They are **user-controlled** (explicit invocation, not automatic).

### How prompts work

- Structured templates defining expected inputs and interaction patterns.
- Context-aware: can reference available resources & tools to create comprehensive workflows.
- Support parameter completion to help discover valid argument values.

### Protocol ops

| Method         | Purpose                    | Returns                               |
| -------------- | -------------------------- | ------------------------------------- |
| `prompts/list` | Discover available prompts | Array of prompt descriptors           |
| `prompts/get`  | Retrieve prompt details    | Full prompt definition with arguments |

### Example: "Plan a vacation" prompt

```json
{
  "name": "plan-vacation",
  "title": "Plan a vacation",
  "description": "Guide through vacation planning process",
  "arguments": [
    { "name": "destination", "type": "string", "required": true },
    { "name": "duration", "type": "number", "description": "days" },
    { "name": "budget", "type": "number", "required": false },
    { "name": "interests", "type": "array", "items": { "type": "string" } }
  ]
}
```

Flow: user selects template → provides structured input (Barcelona, 7 days, $3000, ["beaches","architecture","food"]) → consistent workflow execution.

### User interaction model

Prompts require explicit invocation. Key principles: easy discovery, clear descriptions, natural argument input with validation, transparent display of underlying template. Common UI: slash commands (`/plan-vacation`), command palettes, dedicated buttons, context menus.

---

## 5. Bringing servers together (multi-server)

The real power emerges when multiple servers work together through a unified interface.

### Visual: multi-server travel planning

```mermaid
flowchart LR
    User --> Host[MCP Host]
    Host --> TS[Travel Server<br/>flights/hotels/itineraries]
    Host --> WS[Weather Server<br/>climate/forecasts]
    Host --> CES[Calendar/Email Server<br/>schedules/comms]
    TS -->|searchFlights, bookHotel| R1[Results]
    WS -->|checkWeather| R2[Results]
    CES -->|createCalendarEvent, sendEmail| R3[Results]
```

### Complete flow (travel example)

1. User invokes `plan-vacation` prompt with arguments (destination, dates, budget, travelers).
2. User selects resources to include: `calendar://my-calendar/June-2024` (Calendar), `travel://preferences/europe` (Travel), `travel://past-trips/Spain-2023` (Travel).
3. AI reads all resources for context (available dates, preferred airlines/hotels, past trips).
4. AI executes tools: `searchFlights()`, `checkWeather()`, then (with approval) `bookHotel()`, `createCalendarEvent()`, `sendEmail()`.

Result: a tailored Barcelona trip researched & booked in minutes instead of hours — combining Resources (context) + Tools (actions) across servers.

---

## 6. Key takeaways

- MCP server = program exposing **Tools / Resources / Prompts**.
- **Tools** = model-controlled actions (JSON Schema, user consent).
- **Resources** = app-controlled read-only context (URIs, MIME types, direct + templates).
- **Prompts** = user-controlled templates (arguments, completion).
- Multi-server composition is where MCP shines.

---

## 7. Self-check questions

1. Which primitive is model-controlled, which is application-controlled, which is user-controlled?
2. Difference between a direct resource and a resource template? Give an example URI for each.
3. What are the four protocol methods for resources?
4. Why do tools require user consent but resources don't necessarily?
5. How does a prompt differ from a tool?
6. In the travel example, which server provides which capability?

# Phase 4 — Patterns: Progress & Subscribe/Notify

> Protocol version: 2026-07-28

---

## 1. Request and Response

Client sends a request; server answers with result or error. While the request is in flight, the server MAY send notifications scoped to it (progress, log messages).

```mermaid
sequenceDiagram
    participant Client
    participant Server
    Client->>Server: request
    Server-->>Client: notifications/progress (optional)
    Server-->>Client: response
```

---

## 2. Progress tracking

Long-running requests report progress via `notifications/progress` (scoped to the request via `progressToken` in `_meta`). The client supplies a `progressToken` to opt in; the server emits progress notifications with `{progress, total, message}`.

Lab: `slow_compute` calls `ctx.report_progress(i, seconds, ...)`; the client's `progress_callback` prints each step.

---

## 3. Subscribe and Notify

To receive change notifications (e.g., `notifications/tools/list_changed`), the client sends a `subscriptions/listen` request naming the notification types it wants. The reply is a long-lived stream of matching notifications, tagged with `subscriptionId`. Stream state is scoped to the request: if the channel is lost, the client re-issues the request.

```mermaid
sequenceDiagram
    participant Client
    participant Server
    Client->>Server: subscriptions/listen (toolsListChanged: true)
    Server-->>Client: notifications/subscriptions/acknowledged
    note over Client,Server: Stream stays open
    Server-->>Client: notifications/tools/list_changed (subscriptionId)
```

Lab: client opens `client.listen(tools_list_changed=True)`; server's `add_tool` calls `ctx.notify_tools_changed()`; client receives `ToolsListChanged` and refreshes `tools/list`.

---

## 4. Key takeaways

- Progress is opt-in via `progressToken`; scoped to the request.
- Subscriptions are opt-in streams; state scoped to the request, not the connection.
- Notifications are best-effort; clients should also poll for freshness.

---

## 5. Self-check questions

1. How does a client opt into progress notifications?
2. What fields does a progress notification carry?
3. How does a client subscribe to tool-list changes?
4. What happens to a subscription stream if the channel drops?
5. Why are notifications considered best-effort?

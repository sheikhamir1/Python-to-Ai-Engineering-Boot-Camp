# Phase 1.3 — Versioning

> Protocol version: 2026-07-28

---

## 1. Version identifier format

MCP uses **string-based version identifiers** in format **`YYYY-MM-DD`**, indicating the last date backwards-incompatible changes were made.

> The protocol version is **NOT incremented** when changes maintain backwards compatibility. This allows incremental improvements while preserving interoperability.

### Visual: version timeline

```mermaid
timeline
    title MCP Protocol Versions
    2024-11-05 : Initial release (legacy handshake)
    2025-03-26 : Lifecycle/transports updates
    2025-06-18 : Elicitation added
    2025-11-25 : Tasks, ping, progress
    2026-07-28 : Current - stateless, server/discover, subscriptions, deprecated roots/sampling/logging
```

---

## 2. Revisions (lifecycle of a spec version)

Each revision may be marked as:

| State       | Meaning                                                                                            |
| ----------- | -------------------------------------------------------------------------------------------------- |
| **Draft**   | In-progress specification, not yet ready for consumption.                                          |
| **Current** | The current protocol version, ready for use; may continue to receive backwards-compatible changes. |
| **Final**   | Past, complete specification that will not be changed.                                             |

The **current** protocol version is **`2026-07-28`**.

---

## 3. Feature states (individual features)

Individual features may additionally be marked **Deprecated** under the feature lifecycle & deprecation policy:

- Feature remains in spec but scheduled for removal.
- Documents a migration path (or states none required).
- Remains in spec for at least **12 months**, or **90 days** under the expedited-removal exception, before eligible for removal.
- Then may be **Removed** in a future revision.

Deprecated features (2026-07-28): **Roots, Sampling, Logging** (server→client logging). See deprecated features registry.

### Visual: feature lifecycle

```mermaid
flowchart LR
    Active[Active] --> Deprecated[Deprecated<br/>12mo or 90d]
    Deprecated --> Removed[Removed]
```

---

## 4. Negotiation (per-request, stateless)

Every request declares the protocol version it uses via the **`io.modelcontextprotocol/protocolVersion`** key in its `_meta` field. On Streamable HTTP, the same value is also carried in the **`MCP-Protocol-Version`** header.

- Clients and servers **MAY** support multiple protocol versions simultaneously.
- If the server doesn't support the requested version → responds with **`UnsupportedProtocolVersionError`** listing the versions it does support.
- Client can retry with a mutually supported version, or surface an error to the user if none exists.

### Up-front discovery (optional)

Clients that want to select a version up front can call **`server/discover`** (mandatory RPC for servers) which returns supported protocol versions, capabilities, and identity in one request. Calling it is optional — a client may send any request directly and handle a version error if it comes back.

### Visual: version negotiation

```mermaid
sequenceDiagram
    participant Client
    participant Server
    Client->>Server: request (_meta.protocolVersion = 2026-07-28)
    alt supported
        Server-->>Client: normal response
    else not supported
        Server-->>Client: UnsupportedProtocolVersionError (supportedVersions[])
        Client->>Server: retry with mutually supported version
    end
```

---

## 5. Backward compatibility with initialization-based versions

For interoperability with servers/clients that implement the **handshake-based** protocol revisions (`2025-11-25` and earlier), see the "Backward Compatibility" section of the spec. The 2026-07-28 era moved from a connection-level `initialize` handshake to **per-request** version declaration, so newer SDKs (e.g. TS `serveStdio`) negotiate automatically and can answer both 2026-07-28 clients and legacy `initialize`-handshake clients.

---

## 6. Key takeaways

- Version = date `YYYY-MM-DD` of last breaking change; backwards-compatible changes don't bump it.
- Revisions: Draft → Current → Final.
- Features: Active → Deprecated (12mo/90d) → Removed.
- Version is declared **per request** in `_meta` (and `MCP-Protocol-Version` header on HTTP).
- Mismatch → `UnsupportedProtocolVersionError`; client retries or errors.
- `server/discover` lets clients pick a version up front (optional).
- Legacy interop handled via backward-compat rules.

---

## 7. Self-check questions

1. What format do MCP version identifiers use, and when is the version incremented?
2. Name the three revision states and what "Current" means.
3. How long must a deprecated feature remain before removal (normal vs expedited)?
4. Where is the protocol version declared on a request (two places)?
5. What error does a server return if it doesn't support the requested version?
6. Is calling `server/discover` mandatory for clients? For servers?
7. Which older revisions used a handshake-based (initialize) model?

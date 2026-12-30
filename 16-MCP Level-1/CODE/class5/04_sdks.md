# Phase 2.4 — SDKs

> Protocol version: 2026-07-28

---

## 1. What SDKs provide

Official SDKs for building MCP servers and clients. SDKs classified into tiers based on feature completeness, protocol support, and maintenance commitment (see SDK Tiering System).

## 2. Available SDKs

| SDK        | Repository                          | Tier   |
| ---------- | ----------------------------------- | ------ |
| TypeScript | modelcontextprotocol/typescript-sdk | Tier 1 |
| Python     | modelcontextprotocol/python-sdk     | Tier 1 |
| C#         | modelcontextprotocol/csharp-sdk     | Tier 1 |
| Go         | modelcontextprotocol/go-sdk         | Tier 1 |
| Rust       | modelcontextprotocol/rust-sdk       | Tier 1 |
| Ruby       | modelcontextprotocol/ruby-sdk       | Tier 1 |
| Java       | modelcontextprotocol/java-sdk       | Tier 2 |
| Swift      | modelcontextprotocol/swift-sdk      | Tier 3 |
| PHP        | modelcontextprotocol/php-sdk        | Tier 3 |
| Kotlin     | modelcontextprotocol/kotlin-sdk     | Tier 3 |

### Visual: tier pyramid

```mermaid
flowchart TB
    subgraph T1["Tier 1 (full features, strong maintenance)"]
        TS[TypeScript]
        PY[Python]
        CS[C#]
        GO[Go]
        RS[Rust]
        RB[Ruby]
    end
    subgraph T2["Tier 2 (good support)"]
        JV[Java]
    end
    subgraph T3["Tier 3 (community/early)"]
        SW[Swift]
        PHP[PHP]
        KT[Kotlin]
    end
```

## 3. What all SDKs support

Each SDK provides same functionality but follows idioms/best practices of its language. All support:

- Creating MCP servers exposing tools, resources, prompts
- Building MCP clients connecting to any MCP server
- Local and remote transport protocols
- Protocol compliance with type safety

## 4. Getting started

Visit the SDK page for your chosen language for installation instructions, docs, and examples. Learn more about tier meanings at SDK Tiering System.

## 5. Next steps

- Build a Server — create your first MCP server
- Build a Client — create apps connecting to MCP servers

---

## 6. Self-check questions

1. Which SDKs are Tier 1? Which are Tier 2 and Tier 3?
2. What do all SDKs support?
3. Where do you find installation instructions for a specific language?
4. What determines an SDK's tier?
5. Name the SDK repository naming pattern.

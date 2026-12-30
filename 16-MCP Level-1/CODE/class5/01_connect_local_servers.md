# Phase 2.1 — Connect to Local MCP Servers

> Protocol version: 2026-07-28

---

## 1. What you'll learn

How to extend an AI client (Claude Desktop used as example) with **local MCP servers** (stdio) to enable file system access and other integrations. Concepts apply to any MCP-compatible client.

End result: Claude can read/write files, create docs, organize folders, search your filesystem — with explicit approval per action.

---

## 2. Prerequisites

- **Claude Desktop** installed (macOS/Windows/Linux), latest version.
- **Node.js** installed (many servers need it). Verify: `node --version`. Install LTS from nodejs.org.

## 3. Understanding MCP servers (recap)

MCP servers are programs running on your computer exposing tools to the client via the standardized protocol. Each action requires your explicit approval. The Filesystem Server exposes: read file contents & directory structures, create files/dirs, move/rename files, search by name/content.

## 4. Installing the Filesystem Server (step-by-step)

**1. Open Claude Desktop Settings** — Claude menu (system menu bar) → "Settings..." (separate from account settings).

**2. Developer tab** → "Edit Config" button → opens `claude_desktop_config.json`:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

**3. Configure** — replace contents with:

```json
// macOS
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/Users/username/Desktop",
        "/Users/username/Downloads"
      ]
    }
  }
}
```

```json
// Windows
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:\\Users\\username\\Desktop",
        "C:\\Users\\username\\Downloads"
      ]
    }
  }
}
```

Config keys: `"filesystem"` friendly name; `"command": "npx"` runs via Node; `"-y"` auto-confirms package install; remaining args = allowed directories.

> ⚠️ Security: only grant directories you're comfortable with Claude reading/modifying. Server runs with your user permissions.

**4. Restart Claude Desktop** completely to load config and start server.

**5. Verify** — click "Add files, connectors, and more" indicator (bottom-left of input) → Connectors → Manage connectors → "filesystem" → view available tools.

### Visual: config → launch → connect

```mermaid
flowchart LR
    Config[claude_desktop_config.json] --> Restart[Restart Claude Desktop]
    Restart --> Npx[npx launches server process]
    Npx --> Stdio[stdio transport]
    Stdio --> Client[MCP Client in host]
    Client --> Tools[Tools available in UI]
```

## 5. Using the Filesystem Server (examples)

- "Can you write a poem and save it to my desktop?" → creates text file.
- "What work-related files are in my downloads folder?" → scans & identifies.
- "Please organize all images on my desktop into a new folder called 'Images'." → creates folder, moves files.

### How approval works

Before any filesystem op, Claude requests your approval. Review each request; deny if uncomfortable.

### Visual: approval gate

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant Server
    Claude->>Server: tools/call (proposed op)
    Server-->>Claude: preview
    Claude->>User: approval dialog
    User-->>Claude: approve / deny
    alt approved
        Claude->>Server: execute
        Server-->>Claude: result
    else denied
        Claude-->>User: cancelled
    end
```

## 6. Troubleshooting

- **Server not showing / hammer icon missing**: restart Claude; check JSON syntax; ensure paths are absolute (not relative); check logs; manually run server command to see errors.
- **Logs location**: macOS `~/Library/Logs/Claude` (`mcp.log`, `mcp-server-SERVERNAME.log`); Windows `%APPDATA%\Claude\logs`. Follow with `tail -n 20 -f ~/Library/Logs/Claude/mcp*.log` (macOS/Linux) or `type "%APPDATA%\Claude\logs\mcp*.log"` (Windows).
- **Tool calls failing silently**: check logs; verify server builds/runs; restart Claude.
- **ENOENT / `${APPDATA}` on Windows**: add expanded `%APPDATA%` value to `env` key in config; install npm globally (`npm install -g npm`) if npx fails.

## 7. Next steps

- Explore other servers (github.com/modelcontextprotocol/servers)
- Build your own server
- Connect to remote servers
- Understand the protocol / architecture

---

## 8. Self-check questions

1. Where is `claude_desktop_config.json` on macOS vs Windows?
2. What does the `-y` flag do in the npx args?
3. Why must directory paths be absolute?
4. How does the approval flow protect the user?
5. Where are MCP logs stored, and what are the two log file types?
6. What Windows-specific env issue can break npx, and how to fix?

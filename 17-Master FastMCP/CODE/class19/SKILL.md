---
name: "category19_todo_server-cli"
description: "CLI for the category19_todo_server MCP server. Call tools, list resources, and get prompts."
---

# category19_todo_server CLI

## Tool Commands

### add_todo

Add a new todo item.

```bash
uv run --with fastmcp python cli.py call-tool add_todo --text <value>
```

| Flag | Type | Required | Description |
|------|------|----------|-------------|
| `--text` | string | yes | Todo text |

### list_todos

List all todo items.

```bash
uv run --with fastmcp python cli.py call-tool list_todos
```

### complete_todo

Mark a todo as complete.

```bash
uv run --with fastmcp python cli.py call-tool complete_todo --todo-id <value>
```

| Flag | Type | Required | Description |
|------|------|----------|-------------|
| `--todo-id` | integer | yes | Todo id to mark complete |

### delete_todo

Delete a todo by id.

```bash
uv run --with fastmcp python cli.py call-tool delete_todo --todo-id <value>
```

| Flag | Type | Required | Description |
|------|------|----------|-------------|
| `--todo-id` | integer | yes | Todo id to delete |

## Utility Commands

```bash
uv run --with fastmcp python cli.py list-tools
uv run --with fastmcp python cli.py list-resources
uv run --with fastmcp python cli.py read-resource <uri>
uv run --with fastmcp python cli.py list-prompts
uv run --with fastmcp python cli.py get-prompt <name> [key=value ...]
```

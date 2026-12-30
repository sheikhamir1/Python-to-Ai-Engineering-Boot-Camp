"""Category 19 — CLI, Testing & Project Configuration: "CLI-Ready Todo Server"

Problem:
    How do I inspect a server's components, install it into various
    clients, generate a typed CLI from it, test it with pytest, and
    configure my project declaratively?

This file is the SERVER part.  It demonstrates a small todo server that
is fully instrumented for development: inspectable, runnable, testable,
and configurable via ``fastmcp.json``.

python -m pip install pytest pytest-asyncio

Run it with:
    fastmcp run category19_todo_server.py
    fastmcp inspect category19_todo_server.py
    fastmcp list category19_todo_server.py


USE_CASE:-
1. Automated smoke test (client.py):

cd D:\Youtube\Python\FASTMCP\FASTMCP\cat19_cli_testing
python category19_client.py

2. Run pytest suite:

python -m pytest test_todo.py -q


3. Inspect the server:

fastmcp inspect category19_todo_server.py

4. List tools from CLI:

fastmcp list category19_todo_server.py

5. Call a tool from CLI:

fastmcp call category19_todo_server.py add_todo text="buy milk"

6. Generate a typed CLI:

fastmcp generate-cli category19_todo_server.py

Then use it:
python cli.py list-tools
python cli.py call-tool add_todo --text "buy milk"
python cli.py call-tool list_todos
7. Run via project config:

fastmcp run fastmcp.json
(Starts the server using the declarative config.)

8. Manual testing (inspector):

fastmcp dev inspector category19_todo_server.py
Browser opens — call tools manually with JSON args.
"""

from __future__ import annotations
from typing import Annotated, Any
from fastmcp import FastMCP

mcp = FastMCP("todo-server")
TODOS: list[dict[str, Any]] = []


@mcp.tool()
def add_todo(text: Annotated[str, "Todo text"]) -> dict[str, Any]:
    """Add a new todo item.

    Args:
        text: The todo text.

    Returns:
        The created todo with its id.
    """
    todo = {"id": len(TODOS) + 1, "text": text, "done": False}
    TODOS.append(todo)
    return todo


@mcp.tool()
def list_todos() -> list[dict[str, Any]]:
    """List all todo items."""
    return list(TODOS)


@mcp.tool()
def complete_todo(todo_id: Annotated[int, "Todo id to mark complete"]) -> dict[str, Any]:
    """Mark a todo as complete.

    Args:
        todo_id: The id of the todo to complete.

    Returns:
        The updated todo.
    """
    for t in TODOS:
        if t["id"] == todo_id:
            t["done"] = True
            return t
    raise ValueError(f"todo {todo_id} not found")


@mcp.tool()
def delete_todo(todo_id: Annotated[int, "Todo id to delete"]) -> str:
    """Delete a todo by id.

    Args:
        todo_id: The id of the todo to delete.

    Returns:
        Confirmation message.
    """
    global TODOS
    before = len(TODOS)
    TODOS = [t for t in TODOS if t["id"] != todo_id]
    if len(TODOS) == before:
        raise ValueError(f"todo {todo_id} not found")
    return f"deleted todo {todo_id}"


@mcp.resource("todos://all")
def todos_resource() -> list[dict[str, Any]]:
    """Expose all todos as a resource."""
    return list(TODOS)


if __name__ == "__main__":
    mcp.run()

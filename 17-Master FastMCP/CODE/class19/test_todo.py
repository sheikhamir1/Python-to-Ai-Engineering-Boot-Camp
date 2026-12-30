"""pytest tests for the CLI-ready todo server (Category 19)."""

from __future__ import annotations
import os
import sys

import pytest
from fastmcp import Client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from category19_todo_server import TODOS, mcp


@pytest.fixture(autouse=True)
def reset_todos():
    TODOS.clear()
    yield
    TODOS.clear()


@pytest.mark.asyncio
async def test_add_todo():
    async with Client(mcp) as client:
        r = await client.call_tool("add_todo", {"text": "buy milk"})
        assert r.data["id"] == 1
        assert r.data["text"] == "buy milk"
        assert r.data["done"] is False


@pytest.mark.asyncio
async def test_list_todos():
    async with Client(mcp) as client:
        await client.call_tool("add_todo", {"text": "a"})
        await client.call_tool("add_todo", {"text": "b"})
        r = await client.call_tool("list_todos", {})
        assert len(r.data) == 2


@pytest.mark.asyncio
async def test_complete_todo():
    async with Client(mcp) as client:
        await client.call_tool("add_todo", {"text": "task"})
        r = await client.call_tool("complete_todo", {"todo_id": 1})
        assert r.data["done"] is True


@pytest.mark.asyncio
async def test_complete_missing():
    async with Client(mcp) as client:
        with pytest.raises(Exception):
            await client.call_tool("complete_todo", {"todo_id": 999})


@pytest.mark.asyncio
async def test_delete_todo():
    async with Client(mcp) as client:
        await client.call_tool("add_todo", {"text": "to delete"})
        r = await client.call_tool("delete_todo", {"todo_id": 1})
        assert "deleted" in r.data
        r = await client.call_tool("list_todos", {})
        assert len(r.data) == 0


@pytest.mark.asyncio
async def test_resource():
    async with Client(mcp) as client:
        await client.call_tool("add_todo", {"text": "res"})
        res = await client.read_resource("todos://all")
        assert "res" in res[0].text

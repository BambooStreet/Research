"""Dispatches tool calls to actual implementation functions."""

import json
from typing import Any


async def execute_tool(name: str, tool_input: dict) -> Any:
    """Execute a tool call and return the result.

    This is the main dispatcher. Search/paper functions are imported lazily
    to avoid circular imports and to allow graceful degradation.
    """
    executors = _get_executors()
    executor = executors.get(name)
    if not executor:
        return {"error": f"Unknown tool: {name}"}

    try:
        result = await executor(**tool_input)
        return result
    except Exception as e:
        return {"error": f"Tool execution failed: {str(e)}"}


def _get_executors() -> dict:
    """Lazy-load executor functions."""
    from backend.search.paper_service import (
        expand_related_papers,
        get_paper_details,
        search_papers,
    )

    return {
        "search_papers": search_papers,
        "get_paper_details": get_paper_details,
        "expand_related_papers": expand_related_papers,
    }

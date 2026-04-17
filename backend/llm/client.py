"""Thin wrapper around the Anthropic SDK with tool-use loop."""

import asyncio
import json
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

import anthropic

from backend.config import settings


@dataclass
class StreamEvent:
    """Events yielded during a streaming response."""

    type: str  # text_delta | tool_status | tool_result | stage_change | artifact_saved | done | error
    data: Any = None


@dataclass
class ToolCall:
    """Represents a single tool call from Claude."""

    id: str
    name: str
    input: dict = field(default_factory=dict)


def _serialize_content_blocks(content) -> list[dict]:
    """Convert Anthropic SDK content blocks to plain dicts for re-submission."""
    blocks = []
    for block in content:
        if block.type == "text":
            blocks.append({"type": "text", "text": block.text})
        elif block.type == "tool_use":
            blocks.append({
                "type": "tool_use",
                "id": block.id,
                "name": block.name,
                "input": block.input,
            })
    return blocks


class ClaudeClient:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    async def stream_with_tools(
        self,
        *,
        system: str,
        messages: list[dict],
        tools: list[dict] | None = None,
        model: str | None = None,
        tool_executor=None,
    ) -> AsyncIterator[StreamEvent]:
        """Call Claude with tool-use loop, yielding events.

        Uses synchronous SDK wrapped in asyncio.to_thread to avoid blocking.
        """
        model = model or settings.model_fast
        current_messages = list(messages)
        max_tool_rounds = 10  # safety limit

        for _ in range(max_tool_rounds):
            # Build API call params
            params: dict[str, Any] = {
                "model": model,
                "max_tokens": settings.max_tokens,
                "system": system,
                "messages": current_messages,
            }
            if tools:
                params["tools"] = tools

            # Call Claude (in thread to avoid blocking event loop)
            response = await asyncio.to_thread(
                self.client.messages.create, **params
            )

            # Process content blocks
            tool_calls: list[ToolCall] = []
            full_text = ""

            for block in response.content:
                if block.type == "text":
                    full_text += block.text
                    yield StreamEvent(type="text_delta", data=block.text)
                elif block.type == "tool_use":
                    tc = ToolCall(id=block.id, name=block.name, input=block.input)
                    tool_calls.append(tc)
                    yield StreamEvent(
                        type="tool_status",
                        data={"tool": block.name, "status": "called"},
                    )

            # If no tool calls, we're done
            if not tool_calls or not tool_executor:
                yield StreamEvent(type="done", data=full_text)
                return

            # Serialize content blocks to dicts for re-submission
            current_messages.append({
                "role": "assistant",
                "content": _serialize_content_blocks(response.content),
            })

            # Execute each tool and collect results
            tool_results = []
            for tc in tool_calls:
                yield StreamEvent(
                    type="tool_status",
                    data={"tool": tc.name, "status": "executing"},
                )
                result = await tool_executor(tc.name, tc.input)
                result_str = json.dumps(result) if not isinstance(result, str) else result
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tc.id,
                    "content": result_str,
                })
                yield StreamEvent(
                    type="tool_result",
                    data={"tool": tc.name, "result_preview": result_str[:200]},
                )

            current_messages.append({"role": "user", "content": tool_results})
            # Loop continues — Claude will respond to tool results

        # If we hit max rounds, return what we have
        yield StreamEvent(type="done", data=full_text)


claude_client = ClaudeClient()

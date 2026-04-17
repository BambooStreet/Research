"""Core orchestrator: loads session, calls Claude, saves artifacts, streams response."""

import json
import re
from collections.abc import AsyncIterator

from sqlalchemy.orm import Session as DBSession

from backend.db.models import Artifact, Message
from backend.db.models import Session as SessionModel
from backend.llm.client import StreamEvent, claude_client
from backend.llm.tool_executor import execute_tool
from backend.llm.tools import ALL_TOOLS
from backend.pipeline.prompts import STAGE_PROMPTS
from backend.pipeline.stages import Stage, detect_stage_transition

# Max messages to send to Claude (keep context manageable)
MAX_HISTORY_MESSAGES = 40


def _build_messages(db_messages: list[Message]) -> list[dict]:
    """Convert DB messages to Anthropic API format.

    If conversation exceeds MAX_HISTORY_MESSAGES, older messages are summarized
    as a context prefix. Consecutive same-role messages are merged.
    """
    total = len(db_messages)
    recent = db_messages[-MAX_HISTORY_MESSAGES:]

    # Build context summary for older messages
    summary_prefix = ""
    if total > MAX_HISTORY_MESSAGES:
        old_messages = db_messages[: total - MAX_HISTORY_MESSAGES]
        old_turns = []
        for msg in old_messages:
            if msg.role == "user":
                old_turns.append(f"User: {msg.content[:100]}")
            elif msg.role == "assistant":
                old_turns.append(f"Assistant: {msg.content[:150]}")
        summary_prefix = (
            "[Earlier conversation summary]\n"
            + "\n".join(old_turns[-10:])  # last 10 old turns
            + "\n[End of summary]\n\n"
        )

    api_messages: list[dict] = []
    for i, msg in enumerate(recent):
        if msg.role not in ("user", "assistant"):
            continue
        content = msg.content
        # Prepend summary to first user message
        if summary_prefix and i == 0 and msg.role == "user":
            content = summary_prefix + content

        # Anthropic API requires alternating user/assistant roles
        if api_messages and api_messages[-1]["role"] == msg.role:
            api_messages[-1]["content"] += "\n\n" + content
        else:
            api_messages.append({"role": msg.role, "content": content})

    # Ensure conversation starts with user message
    if api_messages and api_messages[0]["role"] != "user":
        api_messages = api_messages[1:]

    return api_messages


def _extract_artifact_json(text: str) -> str | None:
    """Extract JSON from ```artifact ... ``` blocks in Claude's response."""
    pattern = r"```artifact\s*\n(.*?)\n```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        try:
            json.loads(match.group(1))
            return match.group(1)
        except json.JSONDecodeError:
            return None
    return None


def _clean_stage_markers(text: str) -> str:
    """Remove stage transition markers from display text."""
    return re.sub(r"\[STAGE:\w+\]", "", text).rstrip()


def _select_model(stage: str) -> str | None:
    """Select model based on stage. Returns None to use default."""
    from backend.config import settings

    if stage in ("refinement", "validation"):
        return settings.model_deep
    return settings.model_fast


async def orchestrate_chat(
    session_id: str,
    user_message: str,
    db: DBSession,
) -> AsyncIterator[StreamEvent]:
    """Main chat orchestration loop."""
    # Load session
    session = db.query(SessionModel).filter_by(id=session_id).first()
    if not session:
        yield StreamEvent(type="error", data="Session not found")
        return

    current_stage = session.current_stage

    # Auto-set title from first message
    if not session.title:
        session.title = user_message[:80]
        db.commit()

    # Save user message
    user_msg = Message(
        session_id=session_id,
        role="user",
        content=user_message,
        stage=current_stage,
    )
    db.add(user_msg)
    db.commit()

    # Build conversation history
    all_messages = (
        db.query(Message)
        .filter_by(session_id=session_id)
        .order_by(Message.created_at.asc())
        .all()
    )
    api_messages = _build_messages(all_messages)

    # Get stage-specific system prompt and model
    system_prompt = STAGE_PROMPTS.get(current_stage, STAGE_PROMPTS["exploration"])
    model = _select_model(current_stage)

    # Stream Claude response
    full_response = ""
    try:
        async for event in claude_client.stream_with_tools(
            system=system_prompt,
            messages=api_messages,
            tools=ALL_TOOLS,
            model=model,
            tool_executor=execute_tool,
        ):
            if event.type == "text_delta":
                full_response += event.data
                yield event
            elif event.type == "done":
                if event.data:
                    full_response = event.data
            elif event.type in ("tool_status", "tool_result"):
                yield event
    except Exception as e:
        error_msg = f"Claude API error: {str(e)}"
        yield StreamEvent(type="error", data=error_msg)
        # Save error as assistant message so context isn't lost
        assistant_msg = Message(
            session_id=session_id,
            role="assistant",
            content=f"[Error: {error_msg}]",
            stage=current_stage,
        )
        db.add(assistant_msg)
        db.commit()
        return

    # Save assistant message
    assistant_msg = Message(
        session_id=session_id,
        role="assistant",
        content=full_response,
        stage=current_stage,
    )
    db.add(assistant_msg)

    # Extract and save artifact if present
    artifact_json = _extract_artifact_json(full_response)
    if artifact_json:
        # Determine version (increment if same stage artifact exists)
        existing_count = (
            db.query(Artifact)
            .filter_by(session_id=session_id, stage=current_stage)
            .count()
        )
        artifact = Artifact(
            session_id=session_id,
            stage=current_stage,
            artifact_type=current_stage,
            content_json=artifact_json,
            version=existing_count + 1,
        )
        db.add(artifact)
        yield StreamEvent(type="artifact_saved", data=current_stage)

    # Detect stage transition
    new_stage = detect_stage_transition(full_response)
    if new_stage and new_stage.value != current_stage:
        old_stage = current_stage
        session.current_stage = new_stage.value
        yield StreamEvent(
            type="stage_change",
            data={"from": old_stage, "to": new_stage.value},
        )

    db.commit()
    yield StreamEvent(type="done", data=None)

import json
import traceback

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session as DBSession

from backend.db.database import get_db
from backend.pipeline.orchestrator import orchestrate_chat
from backend.schemas.api import ChatRequest

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat")
async def chat(body: ChatRequest, db: DBSession = Depends(get_db)):
    async def sse_generator():
        try:
            async for event in orchestrate_chat(body.session_id, body.message, db):
                payload = json.dumps({"type": event.type, "data": event.data}, default=str)
                yield f"data: {payload}\n\n"
        except Exception as e:
            traceback.print_exc()
            error_payload = json.dumps({
                "type": "error",
                "data": f"Server error: {str(e)}",
            })
            yield f"data: {error_payload}\n\n"
            done_payload = json.dumps({"type": "done", "data": None})
            yield f"data: {done_payload}\n\n"

    return StreamingResponse(
        sse_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

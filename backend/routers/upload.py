"""File upload endpoint for user-provided papers."""

import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session as DBSession

from backend.config import settings
from backend.db.database import get_db
from backend.db.models import Paper
from backend.schemas.api import UploadResponse
from backend.search.paper_parser import extract_metadata

router = APIRouter(prefix="/api/upload", tags=["upload"])


@router.post("/paper", response_model=UploadResponse)
async def upload_paper(file: UploadFile, db: DBSession = Depends(get_db)):
    """Upload a PDF or TXT file as a paper source."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    ext = Path(file.filename).suffix.lower()
    if ext not in (".pdf", ".txt", ".text"):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported")

    # Check file size
    content = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds {settings.max_upload_size_mb}MB limit",
        )

    # Save file
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = upload_dir / filename
    file_path.write_bytes(content)

    # Extract metadata
    try:
        metadata = await extract_metadata(str(file_path))
    except Exception as e:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=f"Failed to parse file: {str(e)}")

    # Save to DB
    paper = Paper(
        source_type="user_uploaded",
        title=metadata["title"],
        abstract=metadata["abstract"],
        authors=json.dumps(metadata["authors"]),
        file_path=str(file_path),
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)

    return UploadResponse(paper_id=paper.id, title=paper.title)

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from backend.db.database import get_db
from backend.db.models import Artifact, EvidenceItem, Message
from backend.db.models import Session as SessionModel
from backend.schemas.api import (
    ArtifactOut,
    EvidenceItemOut,
    MessageOut,
    SessionCreate,
    SessionList,
    SessionOut,
)

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.post("", response_model=SessionOut)
def create_session(body: SessionCreate, db: DBSession = Depends(get_db)):
    session = SessionModel(title=body.title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("", response_model=SessionList)
def list_sessions(db: DBSession = Depends(get_db)):
    sessions = (
        db.query(SessionModel)
        .order_by(SessionModel.updated_at.desc())
        .all()
    )
    return SessionList(sessions=sessions)


@router.get("/{session_id}", response_model=SessionOut)
def get_session(session_id: str, db: DBSession = Depends(get_db)):
    session = db.query(SessionModel).filter_by(id=session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/{session_id}")
def delete_session(session_id: str, db: DBSession = Depends(get_db)):
    session = db.query(SessionModel).filter_by(id=session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(session)
    db.commit()
    return {"ok": True}


@router.get("/{session_id}/messages", response_model=list[MessageOut])
def get_messages(session_id: str, db: DBSession = Depends(get_db)):
    messages = (
        db.query(Message)
        .filter_by(session_id=session_id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return messages


@router.get("/{session_id}/artifacts", response_model=list[ArtifactOut])
def get_artifacts(session_id: str, db: DBSession = Depends(get_db)):
    artifacts = (
        db.query(Artifact)
        .filter_by(session_id=session_id)
        .order_by(Artifact.created_at.desc())
        .all()
    )
    return artifacts


@router.get("/{session_id}/evidence", response_model=list[EvidenceItemOut])
def get_evidence(session_id: str, db: DBSession = Depends(get_db)):
    items = (
        db.query(EvidenceItem)
        .filter_by(session_id=session_id)
        .order_by(EvidenceItem.created_at.desc())
        .all()
    )
    return items

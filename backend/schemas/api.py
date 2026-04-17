from datetime import datetime

from pydantic import BaseModel


# --- Session ---

class SessionCreate(BaseModel):
    title: str = ""


class SessionOut(BaseModel):
    id: str
    title: str
    current_stage: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SessionList(BaseModel):
    sessions: list[SessionOut]


# --- Chat ---

class ChatRequest(BaseModel):
    session_id: str
    message: str


# --- Message ---

class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    stage: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Idea ---

class IdeaOut(BaseModel):
    id: int
    session_id: str
    title: str
    description: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Paper ---

class PaperOut(BaseModel):
    id: int
    source_type: str
    external_id: str | None
    title: str
    abstract: str
    authors: str  # JSON string
    year: int | None
    url: str
    citation_count: int | None

    model_config = {"from_attributes": True}


# --- Artifact ---

class ArtifactOut(BaseModel):
    id: int
    session_id: str
    stage: str
    artifact_type: str
    content_json: str
    version: int
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Evidence ---

class EvidenceItemOut(BaseModel):
    id: int
    session_id: str
    idea_id: int | None
    paper_id: int | None
    evidence_type: str
    snippet: str
    note: str
    relevance_score: float | None

    model_config = {"from_attributes": True}


# --- Upload ---

class UploadResponse(BaseModel):
    paper_id: int
    title: str
    source_type: str = "user_uploaded"

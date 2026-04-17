import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, relationship


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return uuid.uuid4().hex


class Base(DeclarativeBase):
    pass


class Session(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True, default=_new_id)
    title = Column(String, default="")
    current_stage = Column(String, default="exploration")
    stage_context = Column(Text, default="{}")  # JSON
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")
    ideas = relationship("Idea", back_populates="session", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="session", cascade="all, delete-orphan")
    evidence_items = relationship("EvidenceItem", back_populates="session", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    role = Column(String, nullable=False)  # user | assistant | tool_result
    content = Column(Text, nullable=False)  # JSON
    tool_calls = Column(Text, nullable=True)  # JSON, nullable
    stage = Column(String, nullable=False)
    created_at = Column(DateTime, default=_utcnow)

    session = relationship("Session", back_populates="messages")


class Idea(Base):
    __tablename__ = "ideas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, default="")
    related_papers = Column(Text, default="[]")  # JSON list
    status = Column(String, default="candidate")  # candidate | selected | refined | validated | killed
    created_at = Column(DateTime, default=_utcnow)

    session = relationship("Session", back_populates="ideas")
    evidence_items = relationship("EvidenceItem", back_populates="idea", cascade="all, delete-orphan")


class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_type = Column(String, nullable=False)  # api | user_uploaded
    external_id = Column(String, nullable=True)  # arxiv id or S2 paper id
    title = Column(String, nullable=False)
    abstract = Column(Text, default="")
    authors = Column(Text, default="[]")  # JSON list
    year = Column(Integer, nullable=True)
    venue = Column(String, default="")
    url = Column(String, default="")
    citation_count = Column(Integer, nullable=True)
    file_path = Column(String, nullable=True)  # for user_uploaded
    created_at = Column(DateTime, default=_utcnow)

    evidence_items = relationship("EvidenceItem", back_populates="paper", cascade="all, delete-orphan")


class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    stage = Column(String, nullable=False)
    artifact_type = Column(String, nullable=False)  # exploration | refinement | validation
    content_json = Column(Text, nullable=False)
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=_utcnow)

    session = relationship("Session", back_populates="artifacts")


class EvidenceItem(Base):
    __tablename__ = "evidence_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    idea_id = Column(Integer, ForeignKey("ideas.id"), nullable=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=True)
    evidence_type = Column(String, default="")  # supports | contradicts | extends | baseline
    snippet = Column(Text, default="")
    note = Column(Text, default="")
    relevance_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=_utcnow)

    session = relationship("Session", back_populates="evidence_items")
    idea = relationship("Idea", back_populates="evidence_items")
    paper = relationship("Paper", back_populates="evidence_items")

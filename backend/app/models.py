import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def new_id() -> str:
    return uuid.uuid4().hex


def now() -> datetime:
    return datetime.now(timezone.utc)


def fk(target: str):
    return mapped_column(ForeignKey(target, ondelete="CASCADE"), index=True)


def children(cls: str, order: str = "id"):
    return relationship(cls, cascade="all, delete-orphan", passive_deletes=True, order_by=f"{cls}.{order}")


class Project(Base):
    __tablename__ = "projects"
    id: Mapped[str] = mapped_column(primary_key=True, default=new_id)
    title: Mapped[str]
    engine: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    message = relationship("Message", uselist=False, cascade="all, delete-orphan", passive_deletes=True)
    requirements = children("Requirement")
    risks = children("Risk")
    brief = relationship("Brief", uselist=False, cascade="all, delete-orphan", passive_deletes=True)


class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[str] = fk("projects.id")
    source: Mapped[str]
    raw_text: Mapped[str] = mapped_column(Text)  # stored unchanged
    segments = children("Segment")


class Segment(Base):
    __tablename__ = "segments"
    id: Mapped[int] = mapped_column(primary_key=True)
    message_id: Mapped[int] = fk("messages.id")
    label: Mapped[str]
    start: Mapped[int]
    end: Mapped[int]


class Requirement(Base):
    """CONFIRMED / UNCLEAR / MISSING / EXCLUDED from analysis; ASSUMPTION only when the user logs one."""
    __tablename__ = "requirements"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[str] = fk("projects.id")
    code: Mapped[str]
    kind: Mapped[str]
    text: Mapped[str] = mapped_column(Text)
    segment_label: Mapped[str | None]
    quote: Mapped[str | None] = mapped_column(Text)
    start: Mapped[int | None]
    end: Mapped[int | None]
    quote2: Mapped[str | None] = mapped_column(Text)
    start2: Mapped[int | None]
    end2: Mapped[int | None]
    occurrences: Mapped[int] = mapped_column(default=0)
    verified: Mapped[bool] = mapped_column(default=False)
    note: Mapped[str] = mapped_column(Text, default="")
    suggestion: Mapped[str | None] = mapped_column(Text)


class Risk(Base):
    __tablename__ = "risks"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[str] = fk("projects.id")
    category: Mapped[str]
    severity: Mapped[str]
    title: Mapped[str]
    why: Mapped[str] = mapped_column(Text)
    evidence: Mapped[str | None] = mapped_column(Text)
    resolved: Mapped[bool] = mapped_column(default=False)
    question = relationship("Question", uselist=False, cascade="all, delete-orphan", passive_deletes=True)


class Question(Base):
    __tablename__ = "questions"
    id: Mapped[int] = mapped_column(primary_key=True)
    risk_id: Mapped[int] = fk("risks.id")
    text: Mapped[str] = mapped_column(Text)
    priority: Mapped[str]


class Brief(Base):
    __tablename__ = "briefs"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[str] = fk("projects.id")
    content: Mapped[dict] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)

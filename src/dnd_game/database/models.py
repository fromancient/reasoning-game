"""
SQLAlchemy models for the D&D simulation database.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Boolean, Float, ForeignKey
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(AsyncAttrs, DeclarativeBase):
    """Base class for all database models."""
    pass


class SessionModel(Base):
    """Game session model."""
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    turn: Mapped[int] = mapped_column(Integer, default=0)
    players: Mapped[List[str]] = mapped_column(JSON, default=list)
    current_player: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active, paused, completed
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata_: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)

    # Relationships
    events: Mapped[List["EventModel"]] = relationship(back_populates="session", cascade="all, delete-orphan")
    characters: Mapped[List["CharacterModel"]] = relationship(back_populates="session", cascade="all, delete-orphan")
    logs: Mapped[List["LogModel"]] = relationship(back_populates="session", cascade="all, delete-orphan")


class EventModel(Base):
    """Game event model."""
    __tablename__ = "events"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(50), ForeignKey("sessions.id"))
    turn: Mapped[int] = mapped_column(Integer)
    event_type: Mapped[str] = mapped_column(String(50))
    actor: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(Text)
    visible_to: Mapped[List[str]] = mapped_column(JSON, default=list)
    metadata_: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    session: Mapped["SessionModel"] = relationship(back_populates="events")


class CharacterModel(Base):
    """Character model."""
    __tablename__ = "characters"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(50), ForeignKey("sessions.id"))
    name: Mapped[str] = mapped_column(String(100))
    character_type: Mapped[str] = mapped_column(String(20))  # player, npc
    hp: Mapped[int] = mapped_column(Integer)
    max_hp: Mapped[int] = mapped_column(Integer)
    ac: Mapped[int] = mapped_column(Integer)
    location: Mapped[str] = mapped_column(String(100))
    inventory: Mapped[List[str]] = mapped_column(JSON, default=list)
    abilities: Mapped[Dict[str, int]] = mapped_column(JSON, default=dict)
    conditions: Mapped[List[str]] = mapped_column(JSON, default=list)
    metadata_: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    session: Mapped["SessionModel"] = relationship(back_populates="characters")


class WorldModel(Base):
    """World state model."""
    __tablename__ = "worlds"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(50), ForeignKey("sessions.id"), unique=True)
    locations: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    current_scene: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    world_facts: Mapped[List[str]] = mapped_column(JSON, default=list)
    active_quests: Mapped[List[str]] = mapped_column(JSON, default=list)
    metadata_: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LogModel(Base):
    """Structured log model."""
    __tablename__ = "logs"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(50), ForeignKey("sessions.id"))
    turn: Mapped[int] = mapped_column(Integer)
    level: Mapped[str] = mapped_column(String(10))
    event_type: Mapped[str] = mapped_column(String(50))
    actor: Mapped[str] = mapped_column(String(50))
    message: Mapped[str] = mapped_column(Text)
    context: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    reasoning_trace: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    state_diff: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    visible_to: Mapped[List[str]] = mapped_column(JSON, default=list)
    tags: Mapped[List[str]] = mapped_column(JSON, default=list)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    session: Mapped["SessionModel"] = relationship(back_populates="logs")


class RulingModel(Base):
    """GM ruling model."""
    __tablename__ = "rulings"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(50), ForeignKey("sessions.id"))
    turn: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(Text)
    player: Mapped[str] = mapped_column(String(50))
    outcome: Mapped[str] = mapped_column(String(20))
    reasoning_trace: Mapped[Dict[str, Any]] = mapped_column(JSON)
    state_changes: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    challenged: Mapped[bool] = mapped_column(Boolean, default=False)
    challenge_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    revised_outcome: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, default=1.0)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class KnowledgeModel(Base):
    """Knowledge state model."""
    __tablename__ = "knowledge"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(50), ForeignKey("sessions.id"))
    character_name: Mapped[str] = mapped_column(String(50))
    known_facts: Mapped[Dict[str, str]] = mapped_column(JSON, default=dict)  # fact_id -> fact_content
    fact_metadata: Mapped[Dict[str, Dict[str, Any]]] = mapped_column(JSON, default=dict)  # fact_id -> metadata
    knowledge_graph: Mapped[Dict[str, List[str]]] = mapped_column(JSON, default=dict)  # relationships
    last_updated: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

"""
Database layer for the D&D simulation system.
Provides SQLAlchemy-based persistence with async support.
"""

from .connection import get_db, init_db, close_db
from .models import (
    SessionModel, EventModel, CharacterModel, WorldModel,
    LogModel, RulingModel, KnowledgeModel
)
from .repositories import (
    SessionRepository, EventRepository, CharacterRepository,
    LogRepository, RulingRepository, KnowledgeRepository
)

__all__ = [
    "get_db", "init_db", "close_db",
    "SessionModel", "EventModel", "CharacterModel", "WorldModel",
    "LogModel", "RulingModel", "KnowledgeModel",
    "SessionRepository", "EventRepository", "CharacterRepository",
    "LogRepository", "RulingRepository", "KnowledgeRepository"
]

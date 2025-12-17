"""
Repository classes for data access patterns.
Provides clean interfaces for database operations.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy import select, update, delete, desc
from sqlalchemy.ext.asyncio import AsyncSession

from .models import (
    SessionModel, EventModel, CharacterModel, WorldModel,
    LogModel, RulingModel, KnowledgeModel
)


class BaseRepository:
    """Base repository with common operations."""

    def __init__(self, session: AsyncSession):
        self.session = session


class SessionRepository(BaseRepository):
    """Repository for game sessions."""

    async def create_session(self, session_id: str, players: List[str]) -> SessionModel:
        """Create a new game session."""
        session = SessionModel(
            id=session_id,
            players=players,
            metadata_={"version": "1.0", "features": ["challenges_1_4"]}
        )
        self.session.add(session)
        await self.session.flush()
        return session

    async def get_session(self, session_id: str) -> Optional[SessionModel]:
        """Get a session by ID."""
        result = await self.session.execute(
            select(SessionModel).where(SessionModel.id == session_id)
        )
        return result.scalar_one_or_none()

    async def update_session_turn(self, session_id: str, turn: int, current_player: Optional[str] = None):
        """Update session turn information."""
        update_data = {"turn": turn}
        if current_player is not None:
            update_data["current_player"] = current_player

        await self.session.execute(
            update(SessionModel)
            .where(SessionModel.id == session_id)
            .values(**update_data)
        )

    async def list_sessions(self, limit: int = 50) -> List[SessionModel]:
        """List recent sessions."""
        result = await self.session.execute(
            select(SessionModel)
            .order_by(desc(SessionModel.updated_at))
            .limit(limit)
        )
        return list(result.scalars().all())


class EventRepository(BaseRepository):
    """Repository for game events."""

    async def create_event(self, event: EventModel) -> EventModel:
        """Create a new event."""
        self.session.add(event)
        await self.session.flush()
        return event

    async def get_session_events(self, session_id: str, limit: int = 100) -> List[EventModel]:
        """Get events for a session."""
        result = await self.session.execute(
            select(EventModel)
            .where(EventModel.session_id == session_id)
            .order_by(desc(EventModel.timestamp))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_events_by_turn(self, session_id: str, turn: int) -> List[EventModel]:
        """Get events for a specific turn."""
        result = await self.session.execute(
            select(EventModel)
            .where(EventModel.session_id == session_id, EventModel.turn == turn)
            .order_by(EventModel.timestamp)
        )
        return list(result.scalars().all())


class CharacterRepository(BaseRepository):
    """Repository for characters."""

    async def create_character(self, character: CharacterModel) -> CharacterModel:
        """Create a new character."""
        self.session.add(character)
        await self.session.flush()
        return character

    async def get_session_characters(self, session_id: str) -> List[CharacterModel]:
        """Get all characters for a session."""
        result = await self.session.execute(
            select(CharacterModel).where(CharacterModel.session_id == session_id)
        )
        return list(result.scalars().all())

    async def get_character(self, session_id: str, character_name: str) -> Optional[CharacterModel]:
        """Get a specific character."""
        result = await self.session.execute(
            select(CharacterModel).where(
                CharacterModel.session_id == session_id,
                CharacterModel.name == character_name
            )
        )
        return result.scalar_one_or_none()

    async def update_character(self, character_id: str, updates: Dict[str, Any]):
        """Update character attributes."""
        await self.session.execute(
            update(CharacterModel)
            .where(CharacterModel.id == character_id)
            .values(**updates)
        )


class LogRepository(BaseRepository):
    """Repository for structured logs."""

    async def create_log(self, log: LogModel) -> LogModel:
        """Create a new log entry."""
        self.session.add(log)
        await self.session.flush()
        return log

    async def get_session_logs(self, session_id: str, limit: int = 100) -> List[LogModel]:
        """Get logs for a session."""
        result = await self.session.execute(
            select(LogModel)
            .where(LogModel.session_id == session_id)
            .order_by(desc(LogModel.timestamp))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def search_logs(self, session_id: str, event_type: Optional[str] = None,
                         actor: Optional[str] = None, tags: Optional[List[str]] = None) -> List[LogModel]:
        """Search logs with filters."""
        query = select(LogModel).where(LogModel.session_id == session_id)

        if event_type:
            query = query.where(LogModel.event_type == event_type)
        if actor:
            query = query.where(LogModel.actor == actor)
        if tags:
            # Simple tag filtering (could be enhanced with JSON operators)
            tag_conditions = [LogModel.tags.contains([tag]) for tag in tags]
            if tag_conditions:
                query = query.where(*tag_conditions)

        result = await self.session.execute(query.order_by(desc(LogModel.timestamp)))
        return list(result.scalars().all())


class RulingRepository(BaseRepository):
    """Repository for GM rulings."""

    async def create_ruling(self, ruling: RulingModel) -> RulingModel:
        """Create a new ruling."""
        self.session.add(ruling)
        await self.session.flush()
        return ruling

    async def get_ruling(self, ruling_id: str) -> Optional[RulingModel]:
        """Get a ruling by ID."""
        result = await self.session.execute(
            select(RulingModel).where(RulingModel.id == ruling_id)
        )
        return result.scalar_one_or_none()

    async def get_session_rulings(self, session_id: str, limit: int = 50) -> List[RulingModel]:
        """Get rulings for a session."""
        result = await self.session.execute(
            select(RulingModel)
            .where(RulingModel.session_id == session_id)
            .order_by(desc(RulingModel.timestamp))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_challenged_rulings(self, session_id: str) -> List[RulingModel]:
        """Get rulings that have been challenged."""
        result = await self.session.execute(
            select(RulingModel)
            .where(RulingModel.session_id == session_id, RulingModel.challenged == True)
            .order_by(desc(RulingModel.timestamp))
        )
        return list(result.scalars().all())


class KnowledgeRepository(BaseRepository):
    """Repository for knowledge states."""

    async def create_or_update_knowledge(self, knowledge: KnowledgeModel) -> KnowledgeModel:
        """Create or update knowledge state."""
        existing = await self.get_character_knowledge(knowledge.session_id, knowledge.character_name)
        if existing:
            # Update existing
            await self.session.execute(
                update(KnowledgeModel)
                .where(KnowledgeModel.id == existing.id)
                .values(
                    known_facts=knowledge.known_facts,
                    fact_metadata=knowledge.fact_metadata,
                    knowledge_graph=knowledge.knowledge_graph
                )
            )
            return existing
        else:
            # Create new
            self.session.add(knowledge)
            await self.session.flush()
            return knowledge

    async def get_character_knowledge(self, session_id: str, character_name: str) -> Optional[KnowledgeModel]:
        """Get knowledge state for a character."""
        result = await self.session.execute(
            select(KnowledgeModel).where(
                KnowledgeModel.session_id == session_id,
                KnowledgeModel.character_name == character_name
            )
        )
        return result.scalar_one_or_none()

    async def get_session_knowledge(self, session_id: str) -> List[KnowledgeModel]:
        """Get all knowledge states for a session."""
        result = await self.session.execute(
            select(KnowledgeModel).where(KnowledgeModel.session_id == session_id)
        )
        return list(result.scalars().all())

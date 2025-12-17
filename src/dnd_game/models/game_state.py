"""
Game state models for the D&D simulation system.
Contains the complete state of a game session.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from dataclasses_json import dataclass_json

from .character import PlayerCharacter, NPC
from .world import World


@dataclass_json
@dataclass
class GameEvent:
    """An event that occurred during gameplay."""
    turn: int
    timestamp: datetime
    event_type: str  # "player_action", "gm_resolution", "state_update", "meta"
    actor: str  # Player name, "GM", or "system"
    description: str
    visible_to: List[str] = field(default_factory=list)  # Which characters can see this event
    metadata: Dict[str, Any] = field(default_factory=dict)  # Additional data like reasoning, state changes


@dataclass_json
@dataclass
class GameState:
    """Complete state of a D&D game session."""
    session_id: str
    turn: int = 0
    players: Dict[str, PlayerCharacter] = field(default_factory=dict)
    npcs: Dict[str, NPC] = field(default_factory=dict)
    world: World = field(default_factory=World)
    event_history: List[GameEvent] = field(default_factory=list)
    current_player_turn: Optional[str] = None
    campaign_summary: str = ""  # Compressed summary for long campaigns
    key_facts: Dict[str, Any] = field(default_factory=dict)  # Structured memory for important facts
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def add_event(self, event: GameEvent) -> None:
        """Add an event to the history and update timestamp."""
        self.event_history.append(event)
        self.updated_at = datetime.now()

    def get_recent_events(self, n: int = 10) -> List[GameEvent]:
        """Get the N most recent events."""
        return self.event_history[-n:] if len(self.event_history) >= n else self.event_history

    def get_events_visible_to(self, character_name: str) -> List[GameEvent]:
        """Get events visible to a specific character."""
        return [event for event in self.event_history if character_name in event.visible_to or "GM" in event.visible_to]

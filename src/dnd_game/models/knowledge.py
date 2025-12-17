"""
Knowledge models for the D&D simulation system.
Handles perspective filtering and information visibility (Challenge 2).
"""

from typing import Dict, Set, List
from dataclasses import dataclass, field
from dataclasses_json import dataclass_json


@dataclass_json
@dataclass
class EventVisibility:
    """Tracks which characters can see a particular event or piece of information."""
    event_id: str
    visible_to: Set[str]  # Character names who can see this
    content: str  # The actual content of the event/information
    category: str  # "action", "dialogue", "observation", "secret"


@dataclass_json
@dataclass
class KnowledgeState:
    """Tracks what each character knows in the game."""
    character_knowledge: Dict[str, Set[str]] = field(default_factory=dict)  # character_name -> set of known fact IDs
    fact_registry: Dict[str, str] = field(default_factory=dict)  # fact_id -> fact content
    event_visibility: Dict[str, EventVisibility] = field(default_factory=dict)  # event_id -> visibility info

    def add_fact(self, fact_id: str, content: str, visible_to: List[str]) -> None:
        """Add a fact to the knowledge registry with visibility rules."""
        self.fact_registry[fact_id] = content

        for character in visible_to:
            if character not in self.character_knowledge:
                self.character_knowledge[character] = set()
            self.character_knowledge[character].add(fact_id)

        # Track visibility metadata
        self.event_visibility[fact_id] = EventVisibility(
            event_id=fact_id,
            visible_to=set(visible_to),
            content=content,
            category="fact"
        )

    def get_character_knowledge(self, character_name: str) -> List[str]:
        """Get all facts known to a character."""
        if character_name not in self.character_knowledge:
            return []
        fact_ids = self.character_knowledge[character_name]
        return [self.fact_registry[fact_id] for fact_id in fact_ids if fact_id in self.fact_registry]

    def can_character_see_fact(self, character_name: str, fact_id: str) -> bool:
        """Check if a character can see a specific fact."""
        return character_name in self.character_knowledge and fact_id in self.character_knowledge[character_name]

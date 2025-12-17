"""
World models for the D&D simulation system.
Includes locations, scenes, and world state management.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from dataclasses_json import dataclass_json


@dataclass_json
@dataclass
class Location:
    """A location in the game world."""
    name: str
    description: str
    connected_locations: List[str] = field(default_factory=list)
    items: List[str] = field(default_factory=list)
    npcs: List[str] = field(default_factory=list)
    features: List[str] = field(default_factory=list)  # e.g., ["hidden door", "trapped chest"]


@dataclass_json
@dataclass
class Scene:
    """Current scene description and context."""
    location: str
    description: str
    visible_npcs: List[str] = field(default_factory=list)
    visible_items: List[str] = field(default_factory=list)
    recent_events: List[str] = field(default_factory=list)
    environmental_factors: Dict[str, Any] = field(default_factory=dict)  # e.g., {"lighting": "dim", "weather": "rainy"}


@dataclass_json
@dataclass
class World:
    """The game world containing all locations and current scene."""
    locations: Dict[str, Location] = field(default_factory=dict)
    current_scene: Optional[Scene] = None
    world_facts: List[str] = field(default_factory=list)  # Persistent world knowledge
    active_quests: List[str] = field(default_factory=list)

"""
Enhanced character models for the D&D simulation system.
Includes detailed D&D 5e mechanics, personality systems, and advanced AI behaviors.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from dataclasses_json import dataclass_json
from enum import Enum


class CharacterClass(Enum):
    """D&D character classes."""
    BARBARIAN = "barbarian"
    BARD = "bard"
    CLERIC = "cleric"
    DRUID = "druid"
    FIGHTER = "fighter"
    MONK = "monk"
    PALADIN = "paladin"
    RANGER = "ranger"
    ROGUE = "rogue"
    SORCERER = "sorcerer"
    WARLOCK = "warlock"
    WIZARD = "wizard"


class CharacterRace(Enum):
    """D&D character races."""
    HUMAN = "human"
    ELF = "elf"
    DWARF = "dwarf"
    HALFLING = "halfling"
    GNOME = "gnome"
    HALF_ELF = "half-elf"
    HALF_ORC = "half-orc"
    TIEFLING = "tiefling"
    DRAGONBORN = "dragonborn"


class Alignment(Enum):
    """D&D alignments."""
    LAWFUL_GOOD = "lawful_good"
    NEUTRAL_GOOD = "neutral_good"
    CHAOTIC_GOOD = "chaotic_good"
    LAWFUL_NEUTRAL = "lawful_neutral"
    TRUE_NEUTRAL = "true_neutral"
    CHAOTIC_NEUTRAL = "chaotic_neutral"
    LAWFUL_EVIL = "lawful_evil"
    NEUTRAL_EVIL = "neutral_evil"
    CHAOTIC_EVIL = "chaotic_evil"


@dataclass_json
@dataclass
class AbilityScores:
    """D&D ability scores with modifiers."""
    strength: int = 10
    dexterity: int = 10
    constitution: int = 10
    intelligence: int = 10
    wisdom: int = 10
    charisma: int = 10

    @property
    def strength_modifier(self) -> int:
        return (self.strength - 10) // 2

    @property
    def dexterity_modifier(self) -> int:
        return (self.dexterity - 10) // 2

    @property
    def constitution_modifier(self) -> int:
        return (self.constitution - 10) // 2

    @property
    def intelligence_modifier(self) -> int:
        return (self.intelligence - 10) // 2

    @property
    def wisdom_modifier(self) -> int:
        return (self.wisdom - 10) // 2

    @property
    def charisma_modifier(self) -> int:
        return (self.charisma - 10) // 2


@dataclass_json
@dataclass
class Skills:
    """D&D skills with proficiency bonuses."""
    acrobatics: int = 0
    animal_handling: int = 0
    arcana: int = 0
    athletics: int = 0
    deception: int = 0
    history: int = 0
    insight: int = 0
    intimidation: int = 0
    investigation: int = 0
    medicine: int = 0
    nature: int = 0
    perception: int = 0
    performance: int = 0
    persuasion: int = 0
    religion: int = 0
    sleight_of_hand: int = 0
    stealth: int = 0
    survival: int = 0

    proficient_skills: Set[str] = field(default_factory=set)
    expertise_skills: Set[str] = field(default_factory=set)


@dataclass_json
@dataclass
class Spellcasting:
    """Spellcasting abilities for magic-using characters."""
    spellcasting_ability: Optional[str] = None  # e.g., "intelligence", "wisdom"
    spell_save_dc: int = 13
    spell_attack_modifier: int = 5
    cantrips_known: List[str] = field(default_factory=list)
    spells_known: List[str] = field(default_factory=list)
    spell_slots: Dict[int, int] = field(default_factory=lambda: {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0})


@dataclass_json
@dataclass
class PersonalityTraits:
    """Detailed personality system for characters."""
    traits: List[str] = field(default_factory=list)  # e.g., ["brave", "reckless", "loyal"]
    ideals: List[str] = field(default_factory=list)  # e.g., ["freedom", "justice", "power"]
    bonds: List[str] = field(default_factory=list)  # e.g., ["family", "oath", "treasure"]
    flaws: List[str] = field(default_factory=list)  # e.g., ["greedy", "impulsive", "distrusting"]

    # Behavioral tendencies (0-1 scale)
    aggression: float = 0.5  # How likely to attack
    caution: float = 0.5     # How careful in decisions
    social: float = 0.5      # How social/outgoing
    curious: float = 0.5     # How inquisitive
    moral: float = 0.5       # How concerned with right/wrong


@dataclass_json
@dataclass
class CombatStats:
    """Detailed combat statistics."""
    level: int = 1
    experience: int = 0
    proficiency_bonus: int = 2

    # Combat abilities
    initiative: int = 0
    speed: int = 30  # feet per round
    hit_dice: str = "1d8"  # e.g., "3d10" for fighter
    death_saves_successes: int = 0
    death_saves_failures: int = 0

    # Equipment
    armor: Optional[str] = None
    shield: Optional[str] = None
    weapons: List[str] = field(default_factory=list)

    # Features and traits
    features: List[str] = field(default_factory=list)
    racial_traits: List[str] = field(default_factory=list)
    class_features: List[str] = field(default_factory=list)


@dataclass_json
@dataclass
class Character:
    """Enhanced base character class with full D&D mechanics."""
    name: str
    character_class: CharacterClass = CharacterClass.FIGHTER
    character_race: CharacterRace = CharacterRace.HUMAN
    alignment: Alignment = Alignment.TRUE_NEUTRAL
    background: str = "commoner"

    # Core stats
    level: int = 1
    hp: int = 10
    max_hp: int = 10
    temporary_hp: int = 0
    ac: int = 10
    location: str = "unknown"

    # Ability scores and derived stats
    abilities: AbilityScores = field(default_factory=AbilityScores)
    skills: Skills = field(default_factory=Skills)
    saving_throws: Dict[str, bool] = field(default_factory=lambda: {
        "strength": False, "dexterity": False, "constitution": False,
        "intelligence": False, "wisdom": False, "charisma": False
    })

    # Inventory and equipment
    inventory: List[Dict[str, Any]] = field(default_factory=list)  # Enhanced item objects
    equipped_items: Dict[str, str] = field(default_factory=dict)  # slot -> item_name
    currency: Dict[str, int] = field(default_factory=lambda: {"cp": 0, "sp": 0, "ep": 0, "gp": 0, "pp": 0})

    # Status effects
    conditions: List[str] = field(default_factory=list)
    buffs: List[Dict[str, Any]] = field(default_factory=list)
    debuffs: List[Dict[str, Any]] = field(default_factory=list)

    # Magic (if applicable)
    spellcasting: Optional[Spellcasting] = None

    # Personality and behavior
    personality: PersonalityTraits = field(default_factory=PersonalityTraits)

    # Combat and progression
    combat_stats: CombatStats = field(default_factory=CombatStats)

    # Metadata
    created_at: str = field(default_factory=lambda: __import__('datetime').datetime.now().isoformat())
    last_updated: str = field(default_factory=lambda: __import__('datetime').datetime.now().isoformat())

    @property
    def is_alive(self) -> bool:
        """Check if character is alive."""
        return self.hp > 0

    @property
    def passive_perception(self) -> int:
        """Calculate passive perception score."""
        return 10 + self.skills.perception

    @property
    def spellcasting_modifier(self) -> int:
        """Get spellcasting ability modifier."""
        if not self.spellcasting or not self.spellcasting.spellcasting_ability:
            return 0
        return getattr(self.abilities, f"{self.spellcasting.spellcasting_ability}_modifier")

    def calculate_attack_modifier(self, weapon: str) -> int:
        """Calculate attack modifier for a weapon."""
        # Simplified - would need weapon data for full implementation
        if "finesse" in weapon.lower():
            return max(self.abilities.strength_modifier, self.abilities.dexterity_modifier) + self.combat_stats.proficiency_bonus
        elif "ranged" in weapon.lower():
            return self.abilities.dexterity_modifier + self.combat_stats.proficiency_bonus
        else:
            return self.abilities.strength_modifier + self.combat_stats.proficiency_bonus

    def take_damage(self, damage: int, damage_type: str = "normal") -> Tuple[int, List[str]]:
        """Apply damage and return actual damage taken and any special effects."""
        actual_damage = damage
        effects = []

        # Apply resistances/vulnerabilities (simplified)
        if damage_type == "fire" and "fire resistance" in self.combat_stats.features:
            actual_damage = damage // 2
            effects.append("resisted fire damage")

        # Apply temporary HP first
        if self.temporary_hp > 0:
            temp_damage = min(actual_damage, self.temporary_hp)
            self.temporary_hp -= temp_damage
            actual_damage -= temp_damage

        self.hp -= actual_damage

        # Death saving throws if reduced to 0 HP
        if self.hp <= 0 and not any("unconscious" in condition.lower() for condition in self.conditions):
            self.conditions.append("unconscious")
            effects.append("fell unconscious")

        return actual_damage, effects

    def heal(self, healing: int) -> int:
        """Apply healing and return actual healing received."""
        if not self.is_alive:
            return 0

        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + healing)
        actual_healing = self.hp - old_hp

        # Remove unconscious if healed above 0
        if self.hp > 0 and "unconscious" in self.conditions:
            self.conditions.remove("unconscious")

        return actual_healing


@dataclass_json
@dataclass
class PlayerCharacter(Character):
    """Enhanced player character with campaign-specific attributes."""
    player_id: str = ""  # Will be set when character is created
    secret_objectives: List[str] = field(default_factory=list)
    known_facts: Set[str] = field(default_factory=set)
    disposition_toward_npcs: Dict[str, float] = field(default_factory=dict)  # -1 to 1 scale

    # Campaign progress
    completed_quests: List[str] = field(default_factory=list)
    active_quests: List[str] = field(default_factory=list)
    reputation: Dict[str, int] = field(default_factory=dict)  # faction -> reputation score

    # Player preferences
    preferred_actions: List[str] = field(default_factory=list)  # e.g., ["combat", "social", "exploration"]
    risk_tolerance: float = 0.5  # 0 = very cautious, 1 = very reckless


@dataclass_json
@dataclass
class NPC(Character):
    """Enhanced NPC with detailed motivations, relationships, and AI behaviors."""
    npc_type: str = "commoner"  # e.g., "merchant", "guard", "villager", "monster"
    motivations: List[str] = field(default_factory=list)
    personality: PersonalityTraits = field(default_factory=PersonalityTraits)
    knowledge: List[str] = field(default_factory=list)

    # Relationships and social dynamics
    disposition_toward_players: Dict[str, float] = field(default_factory=dict)  # -1 to 1 scale
    relationship_history: List[Dict[str, Any]] = field(default_factory=list)
    alliances: List[str] = field(default_factory=list)
    enemies: List[str] = field(default_factory=list)

    # AI behavior parameters
    decision_weights: Dict[str, float] = field(default_factory=lambda: {
        "self_preservation": 0.8,
        "group_benefit": 0.6,
        "personal_gain": 0.5,
        "moral_considerations": 0.4,
        "long_term_planning": 0.3
    })

    # Schedule and routines
    schedule: Dict[str, str] = field(default_factory=dict)  # hour -> activity
    current_activity: str = "idle"

    # Special abilities (for monsters/NPCs)
    special_abilities: List[Dict[str, Any]] = field(default_factory=list)

    def calculate_disposition_change(self, player_name: str, action: str, context: Dict[str, Any]) -> float:
        """Calculate how an action affects this NPC's disposition toward a player."""
        # Simplified disposition calculation
        change = 0.0

        if action == "helped" or action == "gave_gift":
            change += 0.2
        elif action == "attacked" or action == "stole":
            change -= 0.3
        elif action == "insulted":
            change -= 0.1

        # Apply personality modifiers
        if self.personality.moral > 0.7 and action in ["stole", "attacked"]:
            change -= 0.1  # Very moral NPCs react more strongly to immoral actions

        if self.personality.aggression > 0.7 and action == "provoked":
            change -= 0.2  # Aggressive NPCs get angry more easily

        return change

    def should_react_aggressively(self, threat_level: float) -> bool:
        """Determine if NPC should react aggressively to a threat."""
        aggression_threshold = 1.0 - self.personality.aggression  # Lower aggression = higher threshold
        caution_modifier = self.personality.caution - 0.5  # -0.5 to +0.5

        threshold = aggression_threshold + caution_modifier
        return threat_level > threshold

    def generate_dialogue_response(self, player_input: str, context: Dict[str, Any]) -> str:
        """Generate contextual dialogue response based on NPC personality."""
        # This would use LLM in full implementation
        # Simplified version for now
        if self.personality.social > 0.7:
            return "I'm always happy to chat! What would you like to know?"
        elif self.personality.aggression > 0.7:
            return "What do you want? Make it quick."
        else:
            return "Hello there. How can I help you?"

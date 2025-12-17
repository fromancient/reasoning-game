"""
Game State Manager.
Handles persistence, updates, and state transitions for the game.
"""

import json
from typing import Dict, List, Optional, Any
from pathlib import Path
from dataclasses import asdict

from ..models.game_state import GameState, GameEvent
from ..models.character import PlayerCharacter, NPC
from ..models.world import World, Location, Scene
from ..models.knowledge import KnowledgeState


class GameStateManager:
    """Manages game state persistence and updates."""

    def __init__(self, save_dir: str = "saves"):
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(exist_ok=True)

    def save_game_state(self, game_state: GameState, knowledge_state: KnowledgeState) -> None:
        """Save the complete game state to disk."""
        save_data = {
            "game_state": asdict(game_state),
            "knowledge_state": asdict(knowledge_state)
        }

        save_file = self.save_dir / f"{game_state.session_id}.json"
        with open(save_file, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, indent=2, default=str)

    def load_game_state(self, session_id: str) -> tuple[Optional[GameState], Optional[KnowledgeState]]:
        """Load a game state from disk."""
        save_file = self.save_dir / f"{session_id}.json"
        if not save_file.exists():
            return None, None

        with open(save_file, 'r', encoding='utf-8') as f:
            save_data = json.load(f)

        # Reconstruct objects from dicts
        game_state_dict = save_data["game_state"]

        # Reconstruct players
        players = {}
        for name, player_dict in game_state_dict["players"].items():
            players[name] = PlayerCharacter(**player_dict)

        # Reconstruct NPCs
        npcs = {}
        for name, npc_dict in game_state_dict["npcs"].items():
            npcs[name] = NPC(**npc_dict)

        # Reconstruct world
        world_dict = game_state_dict["world"]
        locations = {}
        for name, loc_dict in world_dict["locations"].items():
            locations[name] = Location(**loc_dict)

        world = World(
            locations=locations,
            current_scene=Scene(**world_dict["current_scene"]) if world_dict["current_scene"] else None,
            world_facts=world_dict["world_facts"],
            active_quests=world_dict["active_quests"]
        )

        # Reconstruct events
        events = []
        for event_dict in game_state_dict["event_history"]:
            events.append(GameEvent(**event_dict))

        game_state = GameState(
            session_id=session_id,
            turn=game_state_dict["turn"],
            players=players,
            npcs=npcs,
            world=world,
            event_history=events,
            current_player_turn=game_state_dict["current_player_turn"],
            campaign_summary=game_state_dict["campaign_summary"],
            key_facts=game_state_dict["key_facts"]
        )

        # Reconstruct knowledge state
        knowledge_dict = save_data["knowledge_state"]

        # Convert character_knowledge values from lists back to sets
        if "character_knowledge" in knowledge_dict:
            knowledge_dict["character_knowledge"] = {
                char: set(facts) for char, facts in knowledge_dict["character_knowledge"].items()
            }

        # Convert event_visibility visible_to from lists back to sets
        if "event_visibility" in knowledge_dict:
            for event_id, event_data in knowledge_dict["event_visibility"].items():
                if "visible_to" in event_data and isinstance(event_data["visible_to"], list):
                    event_data["visible_to"] = set(event_data["visible_to"])

        knowledge_state = KnowledgeState(**knowledge_dict)

        return game_state, knowledge_state

    def create_new_game(self, session_id: str, player_names: List[str]) -> tuple[GameState, KnowledgeState]:
        """Create a new game session with default setup."""

        # Create players
        players = {}
        for name in player_names:
            players[name] = PlayerCharacter(
                name=name,
                player_id=name,
                hp=20,
                max_hp=20,
                ac=15,
                location="dungeon_entrance",
                inventory=["backpack", "torch", "dagger"],
                abilities={
                    "strength": 14, "dexterity": 14, "constitution": 14,
                    "intelligence": 12, "wisdom": 13, "charisma": 10
                }
            )

        # Create NPCs
        npcs = {
            "captain_vex": NPC(
                name="Captain Vex",
                hp=25,
                max_hp=25,
                ac=16,
                location="guard_post",
                inventory=["sword", "shield", "keys"],
                motivations=["loyal to the king", "values honor above gold"],
                personality="suspicious of strangers, formal military bearing",
                knowledge=["The king is preparing for war", "Strangers often bring trouble"],
                disposition_toward_players={name: "neutral" for name in player_names}
            )
        }

        # Create world
        locations = {
            "dungeon_entrance": Location(
                name="Dungeon Entrance",
                description="A dark stone entrance leading into an ancient dungeon. Torches flicker on the walls.",
                connected_locations=["guard_room", "outside"],
                items=["torch"],
                npcs=["captain_vex"],
                features=["heavy iron door", "guard post"]
            ),
            "guard_room": Location(
                name="Guard Room",
                description="A small room with a wooden table, chairs, and a weapons rack.",
                connected_locations=["dungeon_entrance", "treasure_room"],
                items=["healing_potion"],
                features=["locked door to treasure room"]
            ),
            "treasure_room": Location(
                name="Treasure Room",
                description="A chamber filled with chests and glittering treasures.",
                connected_locations=["guard_room"],
                items=["gold_coins", "magic_sword", "brass_key"],
                features=["trapped chest"]
            )
        }

        world = World(
            locations=locations,
            current_scene=Scene(
                location="dungeon_entrance",
                description="You stand before the entrance to an ancient dungeon. Captain Vex, a stern-looking guard, stands watch.",
                visible_npcs=["captain_vex"],
                visible_items=["torch"]
            ),
            world_facts=["This dungeon was built centuries ago by an ancient civilization."],
            active_quests=["Explore the dungeon", "Find the treasure"]
        )

        # Create game state
        game_state = GameState(
            session_id=session_id,
            players=players,
            npcs=npcs,
            world=world,
            current_player_turn=player_names[0] if player_names else None  # Set first player as current
        )

        # Create knowledge state
        knowledge_state = KnowledgeState()

        # Initialize knowledge - players know basic facts
        for player_name in player_names:
            knowledge_state.add_fact(
                f"player_{player_name}_start",
                f"{player_name} begins their adventure at the dungeon entrance.",
                [player_name, "GM"]
            )

        return game_state, knowledge_state

    def update_game_state(self, game_state: GameState, updates: Dict[str, Any]) -> GameState:
        """Apply updates to the game state."""

        # Handle character updates
        if "character_updates" in updates:
            for player_name, changes in updates["character_updates"].items():
                if player_name in game_state.players:
                    player = game_state.players[player_name]
                    if "hp" in changes:
                        player.hp = max(0, min(player.max_hp, player.hp + changes["hp"]))
                    if "inventory" in changes:
                        for item in changes["inventory"]:
                            if item.startswith("-"):
                                # Remove item
                                item_name = item[1:]
                                if item_name in player.inventory:
                                    player.inventory.remove(item_name)
                            else:
                                # Add item
                                player.inventory.append(item)

        # Handle world updates
        if "world_updates" in updates:
            world_updates = updates["world_updates"]
            if "location" in world_updates:
                # Player moved
                for player in game_state.players.values():
                    player.location = world_updates["location"]

            if "items" in world_updates:
                current_loc = game_state.world.current_scene.location if game_state.world.current_scene else None
                if current_loc and current_loc in game_state.world.locations:
                    location = game_state.world.locations[current_loc]
                    for item in world_updates["items"]:
                        if item.startswith("-"):
                            item_name = item[1:]
                            if item_name in location.items:
                                location.items.remove(item_name)
                        else:
                            location.items.append(item)

        return game_state

"""
Player Agent implementation.
Represents individual player characters with their own knowledge and objectives.
"""

from typing import Dict, List, Optional, Any, Tuple
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from ..models.game_state import GameState
from ..models.character import PlayerCharacter
from ..models.knowledge import KnowledgeState
from ..logging.logger import GameLogger


class PlayerAgent:
    """Player agent that represents a character in the game."""

    def __init__(self, player_name: str, model_name: str = "gpt-4o-mini", temperature: float = 0.8):
        self.player_name = player_name
        self.model_name = model_name
        self.temperature = temperature
        self.llm = None  # Lazy-loaded
        self.logger: Optional[GameLogger] = None

    def _ensure_llm(self) -> None:
        """Lazy-load LLM."""
        if self.llm is None:
            # Quick check for API keys
            import os
            api_key = os.getenv('LLM_OPENAI_API_KEY')
            if not api_key:
                self.llm = None
                return

            try:
                self.llm = ChatOpenAI(model=self.model_name, temperature=self.temperature)
            except Exception as e:
                print(f"Warning: PlayerAgent LLM initialization failed: {e}")
                self.llm = None

    def set_logger(self, logger: GameLogger) -> None:
        """Set the logger for this agent."""
        self.logger = logger

    def decide_action(self, game_state: GameState, knowledge_state: KnowledgeState,
                     gm_narration: str, recent_events: List[str]) -> str:
        """
        Decide what action the player character should take based on their perspective.
        This implements perspective filtering - players only see what their character knows.
        """

        # Ensure LLM is loaded
        self._ensure_llm()

        # Check if LLM is available
        if self.llm is None:
            # More interesting fallback actions for demo mode
            fallback_actions = [
                "I charge forward with my sword raised, ready to strike at any enemy!",
                "I carefully examine the ancient runes on the walls, searching for hidden meanings.",
                "I cast a magical light spell to illuminate the dark corners of the chamber.",
                "I attempt to pick the lock on the mysterious chest with my thieves' tools.",
                "I shout a battle cry and smash my war hammer against the stone floor to test for traps.",
                "I whisper an incantation and attempt to detect any magical auras in the area.",
                "I carefully search the bodies of fallen enemies for useful items and clues.",
                "I climb onto a nearby crate to get a better view of the chamber.",
                "I toss a coin into a suspicious-looking fountain to test if it's trapped.",
                "I attempt to communicate with any creatures using a few words of their language.",
                "I create a small illusion to distract potential guards while I sneak past.",
                "I brew a quick potion from herbs I gathered earlier to heal my wounds."
            ]
            import random
            action = random.choice(fallback_actions)

            # Log the player action
            if self.logger:
                self.logger.log_player_action(
                    player_name=self.player_name,
                    action=action,
                    context={"gm_narration": gm_narration}
                )

            return action

        # Get filtered context (what this player can see/know)
        player_context = self._build_player_context(game_state, knowledge_state, gm_narration, recent_events)

        # Get player character info
        player = game_state.players.get(self.player_name)
        if not player:
            return "I look around confused, not sure what to do."

        # Create action decision prompt
        prompt = ChatPromptTemplate.from_template("""
You are {player_name}, a Dungeons & Dragons character. You must role-play authentically based on your character sheet and what you know.

Your Character:
Name: {player_name}
HP: {hp}/{max_hp}
Inventory: {inventory}
Abilities: {abilities}
Secret Objectives: {secret_objectives}
Current Location: {location}

What You Can See/Know:
{context}

Recent Events (what you've witnessed):
{recent_events}

Based on your character, personality, objectives, and current situation, decide what action to take. Respond with a clear, specific action that follows D&D action conventions (e.g., "I search the room for hidden doors", "I attack the goblin with my sword", "I cast fireball at the enemies").

Your action should be something your character would realistically attempt given their abilities and situation. Do NOT reference information your character doesn't know or couldn't see.

Action:""")

        # Get action response
        chain = prompt | self.llm | StrOutputParser()
        action = chain.invoke({
            "player_name": self.player_name,
            "hp": player.hp,
            "max_hp": player.max_hp,
            "inventory": ", ".join(player.inventory) if player.inventory else "empty",
            "abilities": player.abilities,
            "secret_objectives": "; ".join(player.secret_objectives) if player.secret_objectives else "none",
            "location": player.location,
            "context": player_context,
            "recent_events": "\n".join(f"- {event}" for event in recent_events[-3:])  # Last 3 events
        }).strip()

        # Log the action
        if self.logger:
            self.logger.log_player_action(
                player_name=self.player_name,
                action=action,
                context={"gm_narration": gm_narration}
            )

        return action

    def _build_player_context(self, game_state: GameState, knowledge_state: KnowledgeState,
                             gm_narration: str, recent_events: List[str]) -> str:
        """Build context visible to this specific player (perspective filtering - Challenge 2)."""

        context_parts = []

        # GM narration (filtered based on what this player should see)
        # In a full implementation, the GM would provide different narrations to different players
        # For now, assume the narration is appropriate for the acting player
        context_parts.append(f"GM Narration: {gm_narration}")

        # Player's known facts (from knowledge state) - this is the key to secrets
        known_facts = knowledge_state.get_character_knowledge(self.player_name)
        if known_facts:
            context_parts.append("What you know:")
            for fact in known_facts[-8:]:  # Show last 8 known facts for better context
                context_parts.append(f"- {fact}")

        # Current scene info (filtered to what player can see based on their knowledge)
        if game_state.world.current_scene:
            scene = game_state.world.current_scene
            context_parts.append(f"Current location: {scene.location}")
            context_parts.append(f"Scene description: {scene.description}")

            # Filter NPCs and items based on knowledge
            known_npcs = []
            known_items = []

            # Check knowledge state for what this player has observed
            for fact in known_facts:
                fact_lower = fact.lower()
                # Extract entity mentions from known facts
                if "captain vex" in fact_lower and "captain vex" not in known_npcs:
                    known_npcs.append("Captain Vex")
                if "goblin" in fact_lower and "goblin" not in known_npcs:
                    known_npcs.append("goblin")
                if "chest" in fact_lower and "chest" not in known_items:
                    known_items.append("chest")
                if "key" in fact_lower and "brass key" not in known_items:
                    known_items.append("brass key")

            if known_npcs:
                context_parts.append(f"You can see these NPCs: {', '.join(known_npcs)}")
            if known_items:
                context_parts.append(f"You can see these items: {', '.join(known_items)}")

        # Show what other players are doing only if this player witnessed it
        other_players_visible = []
        for fact in known_facts:
            if "player" in fact.lower() and self.player_name not in fact:
                other_players_visible.append(fact)

        if other_players_visible:
            context_parts.append("Recent observations of other players:")
            for obs in other_players_visible[-3:]:
                context_parts.append(f"- {obs}")

        return "\n".join(context_parts)

    def respond_to_challenge(self, challenge_description: str, game_state: GameState,
                           knowledge_state: KnowledgeState) -> str:
        """
        Respond to a ruling challenge (Challenge 3).
        Players can challenge GM rulings and provide reasoning.
        """
        player_context = self._build_player_context(game_state, knowledge_state, "", [])

        prompt = ChatPromptTemplate.from_template("""
You are {player_name}, and you're challenging a GM ruling.

The challenged ruling: {challenge}

Your character context:
{context}

Character abilities: {abilities}

Do you want to challenge this ruling? If so, provide your reasoning based on:
- Your character's abilities and knowledge
- Rules or logic you think applies
- Evidence from what you've seen in the game

If you don't challenge it, simply say "I accept the ruling."

Response:""")

        player = game_state.players.get(self.player_name)
        if not player:
            return "I accept the ruling."

        chain = prompt | self.llm | StrOutputParser()
        response = chain.invoke({
            "player_name": self.player_name,
            "challenge": challenge_description,
            "context": player_context,
            "abilities": player.abilities
        }).strip()

        return response

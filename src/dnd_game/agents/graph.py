"""
LangGraph implementation for the D&D game loop.
Orchestrates GM and Player agents in a turn-based game.
"""

from typing import Dict, List, Optional, Any, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from ..models.game_state import GameState
from ..models.knowledge import KnowledgeState
from ..logging.logger import GameLogger
from ..state.memory_manager import MemoryManager
from .gm_agent import GameMasterAgent
from .player_agent import PlayerAgent


class GameStateDict(TypedDict):
    """LangGraph state representation."""
    game_state: GameState
    knowledge_state: KnowledgeState
    current_player: str
    gm_narration: str
    last_action: str
    messages: Annotated[List[Dict], add_messages]


class DNDGameGraph:
    """LangGraph orchestration for the D&D game."""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.logger = GameLogger(session_id)
        self.gm_agent = GameMasterAgent()
        self.memory_manager = MemoryManager()
        self.player_agents: Dict[str, PlayerAgent] = {}

        # Set logger for GM
        self.gm_agent.set_logger(self.logger)

        # Set up self-awareness tools (Challenge 4)
        self.gm_agent.set_self_awareness(self.session_id)

        # Build the graph
        self.graph = self._build_graph()

    def add_player(self, player_name: str) -> None:
        """Add a player to the game."""
        if player_name not in self.player_agents:
            agent = PlayerAgent(player_name)
            agent.set_logger(self.logger)
            self.player_agents[player_name] = agent

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine."""

        def initialize_game(state: GameStateDict) -> Dict:
            """Initialize the game state."""
            return {
                "current_player": list(state["game_state"].players.keys())[0] if state["game_state"].players else None,
                "gm_narration": self.gm_agent.narrate_scene(
                    state["game_state"],
                    list(state["game_state"].players.keys())
                )
            }

        def player_turn(state: GameStateDict) -> Dict:
            """Handle a player's turn."""
            current_player = state["current_player"]
            if not current_player or current_player not in self.player_agents:
                return {"last_action": "No valid player"}

            player_agent = self.player_agents[current_player]

            # Get recent events visible to this player
            recent_events = [
                event.description for event in state["game_state"].get_events_visible_to(current_player)
            ]

            # Player decides action
            action = player_agent.decide_action(
                state["game_state"],
                state["knowledge_state"],
                state["gm_narration"],
                recent_events
            )

            return {"last_action": action}

        def gm_resolution(state: GameStateDict) -> Dict:
            """GM resolves the player action."""
            current_player = state["current_player"]
            action = state["last_action"]

            if not action or action == "No valid player":
                return {"gm_narration": "The game waits..."}

            # GM resolves action
            narration, reasoning, visible_to = self.gm_agent.resolve_action(
                state["game_state"],
                action,
                current_player,
                state["knowledge_state"]
            )

            # Update knowledge state based on visibility
            self._update_knowledge_state(state["knowledge_state"], narration, visible_to)

            return {"gm_narration": narration}

        def advance_turn(state: GameStateDict) -> Dict:
            """Advance to the next player's turn and apply memory management."""
            players = list(state["game_state"].players.keys())
            if not players:
                return {"current_player": None}

            current_idx = players.index(state["current_player"]) if state["current_player"] in players else -1
            next_idx = (current_idx + 1) % len(players)
            next_player = players[next_idx]

            # Advance turn counter in logger
            self.logger.advance_turn()

            # Apply memory consolidation for long campaigns (Challenge 1)
            self.memory_manager.consolidate_memory(state["game_state"], self.logger)

            # Self-reflection and adaptation (Challenge 4)
            adaptation = self.gm_agent.self_reflect_and_adapt(state["game_state"])
            if adaptation:
                # Log adaptation as meta event
                self.logger.log_meta_event(f"Turn {state['game_state'].turn} adaptation: {adaptation}")

            return {"current_player": next_player}

        def should_continue(state: GameStateDict) -> str:
            """Determine if the game should continue."""
            # If this is a single turn execution, end after one cycle
            if state.get("_single_turn"):
                return END
            # Simple condition - continue until manually stopped
            # In a real implementation, you might check for win conditions, etc.
            return "continue" if state["current_player"] else "end"

        # Build the graph
        graph = StateGraph(GameStateDict)

        # Add nodes
        graph.add_node("initialize", initialize_game)
        graph.add_node("player_turn", player_turn)
        graph.add_node("gm_resolution", gm_resolution)
        graph.add_node("advance_turn", advance_turn)

        # Add edges
        graph.add_edge("initialize", "player_turn")
        graph.add_edge("player_turn", "gm_resolution")
        graph.add_edge("gm_resolution", "advance_turn")
        graph.add_conditional_edges(
            "advance_turn",
            should_continue,
            {"continue": "player_turn", "end": END}
        )

        # Set entry point
        graph.set_entry_point("initialize")

        return graph.compile()

    def _update_knowledge_state(self, knowledge_state: KnowledgeState,
                               narration: str, visible_to: List[str]) -> None:
        """Update knowledge state based on event visibility."""
        # Add the narration as a knowable fact
        fact_id = f"event_{len(knowledge_state.fact_registry)}"
        knowledge_state.add_fact(fact_id, narration, visible_to)

    def run_turn(self, game_state: GameState, knowledge_state: KnowledgeState) -> Dict[str, Any]:
        """Run a single turn of the game."""
        initial_state = {
            "game_state": game_state,
            "knowledge_state": knowledge_state,
            "current_player": game_state.current_player_turn,
            "gm_narration": "",
            "last_action": "",
            "messages": []
        }

        # For single turn execution, bypass the graph and run manually
        # This avoids any LangGraph recursion issues

        current_player = initial_state["current_player"]

        # 1. Player decides action (use fallback since no LLM)
        if current_player and current_player in self.player_agents:
            action = self.player_agents[current_player].decide_action(
                initial_state["game_state"],
                initial_state["knowledge_state"],
                initial_state.get("gm_narration", ""),
                []
            )
        else:
            action = "I look around the room."

        # 2. GM resolves action (use fallback since no LLM)
        gm_result = self.gm_agent.resolve_action(
            initial_state["game_state"],
            action,
            current_player or "Unknown",
            initial_state["knowledge_state"]
        )
        narration = gm_result[0]  # Get just the narration

        # 3. Advance to next player
        players = list(initial_state["game_state"].players.keys())
        if players and current_player in players:
            current_idx = players.index(current_player)
            next_idx = (current_idx + 1) % len(players)
            next_player = players[next_idx]
        else:
            next_player = players[0] if players else None

        # Update knowledge state
        self._update_knowledge_state(initial_state["knowledge_state"], narration, ["all"])

        result = {
            "current_player": next_player,
            "gm_narration": narration,
            "last_action": action,
            "messages": []
        }

        # Update the game state with results
        game_state.current_player_turn = result["current_player"]
        game_state.turn += 1

        return result

    def run_game(self, game_state: GameState, knowledge_state: KnowledgeState,
                max_turns: int = 10) -> List[Dict[str, Any]]:
        """Run the game for multiple turns."""
        results = []
        for _ in range(max_turns):
            result = self.run_turn(game_state, knowledge_state)
            results.append(result)

            # Check for end condition
            if not result.get("current_player"):
                break

        return results

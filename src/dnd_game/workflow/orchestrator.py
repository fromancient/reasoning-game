"""
Advanced workflow orchestration for complex D&D game scenarios.
Supports dynamic decision trees, parallel execution, and conditional branching.
"""

from typing import Dict, List, Optional, Any, Callable, Awaitable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum
import asyncio
from datetime import datetime


class WorkflowStatus(Enum):
    """Workflow execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class WorkflowContext:
    """Context passed between workflow nodes."""
    session_id: str
    current_turn: int
    active_players: List[str]
    game_state: Dict[str, Any]
    workflow_data: Dict[str, Any] = field(default_factory=dict)
    execution_history: List[Dict[str, Any]] = field(default_factory=list)

    def add_to_history(self, node_id: str, result: Any, metadata: Optional[Dict] = None):
        """Add execution result to history."""
        self.execution_history.append({
            "node_id": node_id,
            "timestamp": datetime.now().isoformat(),
            "result": result,
            "metadata": metadata or {}
        })


class WorkflowNode(ABC):
    """Abstract base class for workflow nodes."""

    def __init__(self, node_id: str, name: str = ""):
        self.node_id = node_id
        self.name = name or node_id

    @abstractmethod
    async def execute(self, context: WorkflowContext) -> Any:
        """Execute this workflow node."""
        pass

    @abstractmethod
    def get_next_nodes(self, context: WorkflowContext, result: Any) -> List[str]:
        """Determine next nodes to execute based on result."""
        pass


class WorkflowEngine:
    """Advanced workflow engine with parallel execution and complex branching."""

    def __init__(self):
        self.nodes: Dict[str, WorkflowNode] = {}
        self.entry_points: List[str] = []
        self.active_workflows: Dict[str, WorkflowContext] = {}

    def add_node(self, node: WorkflowNode, is_entry: bool = False):
        """Add a node to the workflow."""
        self.nodes[node.node_id] = node
        if is_entry:
            self.entry_points.append(node.node_id)

    def add_edge(self, from_node: str, to_node: str, condition: Optional[Callable] = None):
        """Add an edge between nodes with optional condition."""
        if from_node not in self.nodes:
            raise ValueError(f"Source node {from_node} not found")
        if to_node not in self.nodes:
            raise ValueError(f"Target node {to_node} not found")

        # Store edge information in nodes (implementation depends on node types)
        pass

    async def execute_workflow(self, workflow_id: str, initial_context: WorkflowContext) -> WorkflowStatus:
        """Execute a complete workflow."""
        self.active_workflows[workflow_id] = initial_context

        try:
            # Start with entry points
            current_nodes = self.entry_points.copy()
            visited_nodes = set()

            while current_nodes and not visited_nodes.issuperset(current_nodes):
                # Execute nodes in parallel where possible
                tasks = []
                for node_id in current_nodes:
                    if node_id not in visited_nodes:
                        node = self.nodes[node_id]
                        task = asyncio.create_task(self._execute_node(workflow_id, node))
                        tasks.append((node_id, task))

                # Wait for all current nodes to complete
                results = await asyncio.gather(*[task for _, task in tasks], return_exceptions=True)

                # Process results and determine next nodes
                next_nodes = set()
                for (node_id, _), result in zip(tasks, results):
                    if isinstance(result, Exception):
                        # Handle node failure
                        await self._handle_node_failure(workflow_id, node_id, result)
                        return WorkflowStatus.FAILED

                    visited_nodes.add(node_id)
                    node = self.nodes[node_id]

                    # Get next nodes based on result
                    context = self.active_workflows[workflow_id]
                    next_node_ids = node.get_next_nodes(context, result)
                    next_nodes.update(next_node_ids)

                current_nodes = list(next_nodes - visited_nodes)

            return WorkflowStatus.COMPLETED

        except Exception as e:
            await self._handle_workflow_failure(workflow_id, e)
            return WorkflowStatus.FAILED

    async def _execute_node(self, workflow_id: str, node: WorkflowNode) -> Any:
        """Execute a single node."""
        context = self.active_workflows[workflow_id]
        result = await node.execute(context)
        context.add_to_history(node.node_id, result)
        return result

    async def _handle_node_failure(self, workflow_id: str, node_id: str, error: Exception):
        """Handle node execution failure."""
        context = self.active_workflows[workflow_id]
        context.add_to_history(node_id, None, {"error": str(error), "status": "failed"})

    async def _handle_workflow_failure(self, workflow_id: str, error: Exception):
        """Handle workflow execution failure."""
        context = self.active_workflows.get(workflow_id)
        if context:
            context.workflow_data["error"] = str(error)
            context.workflow_data["status"] = "failed"

    def get_workflow_context(self, workflow_id: str) -> Optional[WorkflowContext]:
        """Get the current context of a workflow."""
        return self.active_workflows.get(workflow_id)

    def cancel_workflow(self, workflow_id: str):
        """Cancel a running workflow."""
        if workflow_id in self.active_workflows:
            context = self.active_workflows[workflow_id]
            context.workflow_data["status"] = "cancelled"


class GameOrchestrator:
    """High-level game orchestrator using the workflow engine."""

    def __init__(self):
        self.workflow_engine = WorkflowEngine()
        self.active_games: Dict[str, str] = {}  # session_id -> workflow_id

    async def start_game_session(self, session_id: str, players: List[str]) -> str:
        """Start a new game session with workflow orchestration."""

        # Create workflow context
        context = WorkflowContext(
            session_id=session_id,
            current_turn=1,
            active_players=players,
            game_state={
                "players": players,
                "current_player": players[0] if players else None,
                "game_phase": "setup"
            }
        )

        # Build the game workflow
        workflow_id = f"game_{session_id}"
        await self._build_game_workflow(workflow_id, players)

        # Start workflow execution
        self.active_games[session_id] = workflow_id

        # Execute in background
        asyncio.create_task(
            self.workflow_engine.execute_workflow(workflow_id, context)
        )

        return workflow_id

    async def _build_game_workflow(self, workflow_id: str, players: List[str]):
        """Build the complex game workflow with conditional branching."""

        from .nodes import (
            PlayerTurnNode, GMResolutionNode, CombatNode,
            SocialEncounterNode, ExplorationNode, QuestNode
        )

        # Create nodes
        setup_node = SetupNode("setup", "Game Setup")
        turn_loop_node = TurnLoopNode("turn_loop", "Main Turn Loop")
        end_game_node = EndGameNode("end_game", "Game End")

        # Add nodes to engine
        self.workflow_engine.add_node(setup_node, is_entry=True)
        self.workflow_engine.add_node(turn_loop_node)
        self.workflow_engine.add_node(end_game_node)

        # Dynamic player turn nodes
        for player in players:
            player_node = PlayerTurnNode(f"player_{player}", f"{player}'s Turn", player)
            gm_node = GMResolutionNode(f"gm_{player}", f"GM Resolution for {player}", player)

            self.workflow_engine.add_node(player_node)
            self.workflow_engine.add_node(gm_node)

            # Connect player -> GM -> next player
            self.workflow_engine.add_edge(f"player_{player}", f"gm_{player}")
            if players.index(player) < len(players) - 1:
                next_player = players[players.index(player) + 1]
                self.workflow_engine.add_edge(f"gm_{player}", f"player_{next_player}")
            else:
                self.workflow_engine.add_edge(f"gm_{player}", "turn_loop")

        # Add conditional nodes for different scenarios
        combat_node = CombatNode("combat", "Combat Encounter")
        social_node = SocialEncounterNode("social", "Social Encounter")
        exploration_node = ExplorationNode("exploration", "Exploration")
        quest_node = QuestNode("quest", "Quest Event")

        self.workflow_engine.add_node(combat_node)
        self.workflow_engine.add_node(social_node)
        self.workflow_engine.add_node(exploration_node)
        self.workflow_engine.add_node(quest_node)

        # Complex branching logic would be implemented here
        # based on game state, player choices, and random events

    async def process_player_action(self, session_id: str, player: str, action: str):
        """Process a player action through the workflow system."""
        workflow_id = self.active_games.get(session_id)
        if not workflow_id:
            raise ValueError(f"No active workflow for session {session_id}")

        context = self.workflow_engine.get_workflow_context(workflow_id)
        if not context:
            raise ValueError(f"No context found for workflow {workflow_id}")

        # Update context with action
        context.workflow_data["current_action"] = {
            "player": player,
            "action": action,
            "timestamp": datetime.now().isoformat()
        }

        # Trigger workflow continuation
        # (In a full implementation, this would signal the workflow engine)


# Placeholder node classes (would be implemented in nodes.py)
class SetupNode(WorkflowNode):
    async def execute(self, context: WorkflowContext) -> Any:
        return {"status": "initialized"}

    def get_next_nodes(self, context: WorkflowContext, result: Any) -> List[str]:
        return ["turn_loop"]

class TurnLoopNode(WorkflowNode):
    async def execute(self, context: WorkflowContext) -> Any:
        return {"turn": context.current_turn}

    def get_next_nodes(self, context: WorkflowContext, result: Any) -> List[str]:
        players = context.active_players
        return [f"player_{players[0]}"] if players else []

class EndGameNode(WorkflowNode):
    async def execute(self, context: WorkflowContext) -> Any:
        return {"status": "ended"}

    def get_next_nodes(self, context: WorkflowContext, result: Any) -> List[str]:
        return []

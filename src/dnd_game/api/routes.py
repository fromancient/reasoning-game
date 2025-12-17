"""
FastAPI routes for the D&D game API.
Provides endpoints for game management and interaction.
"""

from typing import Dict, List, Optional, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ..agents.graph import DNDGameGraph
from ..state.game_state_manager import GameStateManager
from ..logging.storage import JSONLStorage
from ..utils.ruling_manager import RulingManager
from ..models.game_state import GameState
from ..models.knowledge import KnowledgeState

app = FastAPI(title="D&D Multi-Agent Simulation API", version="1.0.0")

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001"],  # React/Next.js dev servers
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Global instances (in production, use dependency injection)
game_manager = GameStateManager()
log_storage = JSONLStorage()
active_games: Dict[str, DNDGameGraph] = {}

# Pydantic models for API
class NewGameRequest(BaseModel):
    players: List[str]

class PlayerActionRequest(BaseModel):
    player_name: str
    action: str

class ChallengeRulingRequest(BaseModel):
    session_id: str
    player_name: str
    challenge_description: str

class SessionResponse(BaseModel):
    session_id: str
    turn: int
    players: List[str]
    current_player: Optional[str]
    scene_description: str

class ActionResponse(BaseModel):
    narration: str
    visible_to: List[str]
    turn: int
    current_player: Optional[str]

@app.post("/api/games", response_model=Dict[str, str])
async def create_game(request: NewGameRequest):
    """Create a new game session."""
    import uuid
    session_id = str(uuid.uuid4())[:8]

    # Create game state and knowledge state
    game_state, knowledge_state = game_manager.create_new_game(session_id, request.players)

    # Save initial state
    game_manager.save_game_state(game_state, knowledge_state)

    # Create game graph
    game_graph = DNDGameGraph(session_id)
    for player in request.players:
        game_graph.add_player(player)
    active_games[session_id] = game_graph

    return {"session_id": session_id, "message": "Game created successfully"}

@app.get("/api/games/{session_id}", response_model=SessionResponse)
async def get_game_state(session_id: str, player_name: Optional[str] = None):
    """Get the current game state, optionally filtered for a specific player (Challenge 2)."""
    game_state, knowledge_state = game_manager.load_game_state(session_id)
    if not game_state:
        raise HTTPException(status_code=404, detail="Game session not found")

    # Get filtered scene description based on player perspective (Challenge 2)
    scene_description = ""
    visible_npcs = []
    visible_items = []

    if game_state.world.current_scene:
        base_description = game_state.world.current_scene.description

        if player_name and knowledge_state:
            # Filter based on what this player knows (Challenge 2 - Secrets & Lies)
            known_facts = knowledge_state.get_character_knowledge(player_name)

            # Build filtered description
            scene_description = base_description

            # Add only NPCs/items this player has knowledge of
            for fact in known_facts:
                fact_lower = fact.lower()
                if "captain vex" in fact_lower and "captain vex" not in [npc.lower() for npc in visible_npcs]:
                    visible_npcs.append("Captain Vex")
                if "goblin" in fact_lower and "goblin" not in [npc.lower() for npc in visible_npcs]:
                    visible_npcs.append("goblin")
                if "chest" in fact_lower and "chest" not in [item.lower() for item in visible_items]:
                    visible_items.append("chest")
                if "key" in fact_lower and "brass key" not in [item.lower() for item in visible_items]:
                    visible_items.append("brass key")

            if visible_npcs:
                scene_description += f" You can see: {', '.join(visible_npcs)}."
            if visible_items:
                scene_description += f" Notable items: {', '.join(visible_items)}."
        else:
            # GM view - show everything
            scene_description = base_description
            visible_npcs = game_state.world.current_scene.visible_npcs
            visible_items = game_state.world.current_scene.visible_items

    return SessionResponse(
        session_id=session_id,
        turn=game_state.turn,
        players=list(game_state.players.keys()),
        current_player=game_state.current_player_turn,
        scene_description=scene_description
    )

@app.options("/api/games/{session_id}/actions")
async def options_player_action(session_id: str):
    """Handle preflight OPTIONS request for CORS."""
    return {"message": "OK"}

@app.post("/api/games/{session_id}/actions", response_model=ActionResponse)
async def take_player_action(session_id: str, request: PlayerActionRequest):
    """Execute a player action and get GM resolution."""
    # More engaging logging for the live experience
    print(f"⚔️  {request.player_name} unleashes: '{request.action}' - The adventure intensifies!")

    if session_id not in active_games:
        raise HTTPException(status_code=404, detail="Game session not found")

    game_graph = active_games[session_id]
    game_state, knowledge_state = game_manager.load_game_state(session_id)
    if not game_state:
        raise HTTPException(status_code=404, detail="Game state not found")

    # Update current player
    game_state.current_player_turn = request.player_name

    # Run the action through the graph
    result = game_graph.run_turn(game_state, knowledge_state)

    # Enhanced result logging with narrative flair
    narration = result.get("gm_narration", "")
    if narration:
        print(f"🎭 The world responds: {narration[:100]}{'...' if len(narration) > 100 else ''}")
    else:
        print(f"✨ Mystical forces stir as {request.player_name}'s action unfolds...")

    # Save updated state
    game_manager.save_game_state(game_state, knowledge_state)

    return ActionResponse(
        narration=result.get("gm_narration", "No narration generated"),
        visible_to=result.get("visible_to", ["all"]),
        turn=game_state.turn,
        current_player=game_state.current_player_turn
    )

@app.post("/api/games/{session_id}/challenge")
async def challenge_ruling(session_id: str, request: ChallengeRulingRequest):
    """Challenge a GM ruling using structured ruling system (Challenge 3)."""
    game_state, knowledge_state = game_manager.load_game_state(session_id)
    if not game_state:
        raise HTTPException(status_code=404, detail="Game state not found")

    # Initialize ruling manager for this session
    ruling_manager = RulingManager()
    if session_id in active_games:
        game_graph = active_games[session_id]
        if hasattr(game_graph.gm_agent, 'ruling_manager'):
            ruling_manager = game_graph.gm_agent.ruling_manager

    # Find the most recent ruling for this player (simplified - in practice would need ruling ID)
    recent_rulings = ruling_manager.get_ruling_history(request.player_name)
    if not recent_rulings:
        return {
            "error": "No recent rulings found to challenge",
            "challenge_description": request.challenge_description
        }

    # Challenge the most recent ruling
    latest_ruling = recent_rulings[0]
    challenge_valid, response, revised_ruling = ruling_manager.challenge_ruling(
        ruling_id=latest_ruling.id,
        challenge_reason=request.challenge_description,
        challenger=request.player_name,
        context={"game_state": game_state, "turn": game_state.turn}
    )

    # Save updated state
    game_manager.save_game_state(game_state, knowledge_state)

    return {
        "ruling_id": latest_ruling.id,
        "original_outcome": latest_ruling.outcome,
        "challenge_valid": challenge_valid,
        "gm_response": response,
        "ruling_revised": revised_ruling is not None,
        "new_outcome": revised_ruling.outcome if revised_ruling else None,
        "revised_reasoning": revised_ruling.reasoning_trace if revised_ruling else None
    }

@app.get("/api/games/{session_id}/logs")
async def get_game_logs(session_id: str, limit: int = 20):
    """Get recent logs for a game session."""
    logs = log_storage.load_session_logs(session_id)
    recent_logs = logs[-limit:] if len(logs) >= limit else logs

    return {
        "session_id": session_id,
        "total_logs": len(logs),
        "logs": [
            {
                "id": log.id,
                "timestamp": log.timestamp.isoformat(),
                "turn": log.turn,
                "event_type": log.event_type,
                "actor": log.actor,
                "message": log.message,
                "tags": log.tags
            }
            for log in recent_logs
        ]
    }

@app.get("/api/games/{session_id}/players/{player_name}/knowledge")
async def get_player_knowledge(session_id: str, player_name: str):
    """Get knowledge visible to a specific player (Challenge 2)."""
    game_state, knowledge_state = game_manager.load_game_state(session_id)
    if not game_state or not knowledge_state:
        raise HTTPException(status_code=404, detail="Game session not found")

    known_facts = knowledge_state.get_character_knowledge(player_name)

    return {
        "player_name": player_name,
        "known_facts": known_facts,
        "fact_count": len(known_facts)
    }

@app.get("/api/games/{session_id}/self-awareness/logs")
async def get_self_awareness_logs(session_id: str, limit: int = 10):
    """Get recent logs via self-awareness tools (Challenge 4)."""
    from ..utils.self_awareness import SelfAwarenessTools
    tools = SelfAwarenessTools(session_id)
    logs = tools.read_recent_logs(limit)

    return {
        "session_id": session_id,
        "logs": logs,
        "limit": limit
    }

@app.get("/api/games/{session_id}/self-awareness/analyze")
async def analyze_failures(session_id: str):
    """Analyze failure patterns (Challenge 4)."""
    from ..utils.self_awareness import SelfAwarenessTools
    tools = SelfAwarenessTools(session_id)
    analysis = tools.analyze_failure_patterns()

    return {
        "session_id": session_id,
        "analysis": analysis
    }

@app.post("/api/games/{session_id}/self-awareness/explain")
async def explain_system(session_id: str, question: str):
    """Explain how the system works (Challenge 4)."""
    if session_id not in active_games:
        raise HTTPException(status_code=404, detail="Game session not found")

    game_graph = active_games[session_id]
    explanation = game_graph.gm_agent.explain_system(question)

    return {
        "question": question,
        "explanation": explanation
    }

@app.get("/api/games/{session_id}/self-awareness/loop-detect")
async def detect_loops(session_id: str):
    """Detect repetitive loops (Challenge 4)."""
    from ..utils.self_awareness import SelfAwarenessTools
    tools = SelfAwarenessTools(session_id)
    loop_status = tools.detect_loop()

    return {
        "session_id": session_id,
        "loop_detection": loop_status
    }

@app.get("/api/sessions")
async def list_sessions():
    """List all available game sessions."""
    sessions = log_storage.get_sessions()
    session_summaries = []

    for session_id in sessions:
        summary = log_storage.get_session_summary(session_id)
        session_summaries.append(summary)

    return {"sessions": session_summaries}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "dnd-simulation-api"}

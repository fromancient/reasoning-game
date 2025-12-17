#!/usr/bin/env python3
"""
CLI runner for the D&D Multi-Agent Simulation.
Allows running games directly from the command line without the web interface.
"""

import argparse
import sys
from typing import List

from src.dnd_game.agents.graph import DNDGameGraph
from src.dnd_game.state.game_state_manager import GameStateManager
from src.dnd_game.logging.storage import JSONLStorage


def create_game(players: List[str]) -> str:
    """Create a new game and return session ID."""
    import uuid
    session_id = str(uuid.uuid4())[:8]

    game_manager = GameStateManager()
    game_state, knowledge_state = game_manager.create_new_game(session_id, players)
    game_manager.save_game_state(game_state, knowledge_state)

    # Create and setup game graph
    game_graph = DNDGameGraph(session_id)
    for player in players:
        game_graph.add_player(player)

    print(f"Created new game session: {session_id}")
    print(f"Players: {', '.join(players)}")
    print(f"Initial scene: {game_state.world.current_scene.description if game_state.world.current_scene else 'Unknown'}")
    print()

    return session_id


def run_game_session(session_id: str, max_turns: int = 10):
    """Run a game session for the specified number of turns."""
    game_manager = GameStateManager()
    game_state, knowledge_state = game_manager.load_game_state(session_id)

    if not game_state:
        print(f"Error: Game session {session_id} not found.")
        return

    # Create game graph
    game_graph = DNDGameGraph(session_id)
    for player_name in game_state.players.keys():
        game_graph.add_player(player_name)

    print(f"Resuming game session: {session_id}")
    print(f"Current turn: {game_state.turn}")
    print(f"Players: {', '.join(game_state.players.keys())}")
    print()

    # Run the game
    for turn in range(max_turns):
        print(f"=== Turn {game_state.turn + 1} ===")

        # Run one turn
        result = game_graph.run_turn(game_state, knowledge_state)

        # Display results
        current_player = result.get("current_player", "Unknown")
        narration = result.get("gm_narration", "No narration")

        print(f"Current Player: {current_player}")
        print(f"GM Narration: {narration}")
        print()

        # Save state
        game_manager.save_game_state(game_state, knowledge_state)

        # Check if game should end
        if not current_player:
            print("Game ended.")
            break

    print(f"Game session {session_id} completed.")
    print(f"Final turn: {game_state.turn}")
    print(f"Logs saved to: logs/{session_id}.jsonl")


def view_logs(session_id: str, limit: int = 10):
    """View logs for a game session."""
    log_storage = JSONLStorage()
    logs = log_storage.load_session_logs(session_id)

    if not logs:
        print(f"No logs found for session {session_id}")
        return

    print(f"Logs for session {session_id} (showing last {min(limit, len(logs))} entries):")
    print("-" * 80)

    recent_logs = logs[-limit:] if len(logs) >= limit else logs

    for log in recent_logs:
        print(f"[{log.timestamp.strftime('%H:%M:%S')}] Turn {log.turn} | {log.event_type.upper()} | {log.actor}: {log.message}")
        if log.tags:
            print(f"  Tags: {', '.join(log.tags)}")
        print()


def main():
    parser = argparse.ArgumentParser(description="D&D Multi-Agent Simulation CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Create game command
    create_parser = subparsers.add_parser("create", help="Create a new game")
    create_parser.add_argument("players", nargs="+", help="Player names")

    # Run game command
    run_parser = subparsers.add_parser("run", help="Run a game session")
    run_parser.add_argument("session_id", help="Game session ID")
    run_parser.add_argument("--turns", type=int, default=10, help="Number of turns to run")

    # View logs command
    logs_parser = subparsers.add_parser("logs", help="View game logs")
    logs_parser.add_argument("session_id", help="Game session ID")
    logs_parser.add_argument("--limit", type=int, default=10, help="Number of log entries to show")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    if args.command == "create":
        session_id = create_game(args.players)
        print(f"To run this game, use: python run_game.py run {session_id}")

    elif args.command == "run":
        run_game_session(args.session_id, args.turns)

    elif args.command == "logs":
        view_logs(args.session_id, args.limit)


if __name__ == "__main__":
    main()

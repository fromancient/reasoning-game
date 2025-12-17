"""
Pytest configuration and fixtures for the D&D simulation tests.
"""

import pytest
import asyncio
from typing import Dict, Any
from unittest.mock import AsyncMock, MagicMock

from src.dnd_game.config import Settings
from src.dnd_game.database.connection import init_db, close_db
from src.dnd_game.agents.graph import DNDGameGraph
from src.dnd_game.models.game_state import GameState
from src.dnd_game.models.knowledge import KnowledgeState


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def db_session():
    """Database session fixture."""
    await init_db()
    yield
    await close_db()


@pytest.fixture
def test_settings():
    """Test settings fixture."""
    settings = Settings()
    settings.database.url = "sqlite+aiosqlite:///:memory:"
    settings.game.max_turns_per_session = 50
    return settings


@pytest.fixture
def mock_llm():
    """Mock LLM for testing."""
    mock = AsyncMock()
    mock.invoke.return_value = MagicMock(content="Mock response")
    return mock


@pytest.fixture
async def test_game_state():
    """Test game state fixture."""
    players = {
        "throg": MagicMock(
            name="Throg",
            hp=20,
            max_hp=20,
            abilities={"strength": 16, "dexterity": 12}
        ),
        "elara": MagicMock(
            name="Elara",
            hp=18,
            max_hp=18,
            abilities={"intelligence": 16, "wisdom": 14}
        )
    }

    world = MagicMock()
    world.current_scene = MagicMock(
        description="A dark dungeon entrance",
        visible_npcs=["guard"],
        visible_items=["torch"]
    )

    game_state = GameState(
        session_id="test_session_123",
        players=players,
        world=world,
        turn=1
    )

    return game_state


@pytest.fixture
async def test_knowledge_state():
    """Test knowledge state fixture."""
    knowledge_state = KnowledgeState()

    # Add some test knowledge
    knowledge_state.add_fact("torch_visible", "There is a torch by the entrance", ["throg", "elara", "GM"])
    knowledge_state.add_fact("guard_present", "A guard stands watch", ["throg"])

    return knowledge_state


@pytest.fixture
async def test_game_graph(test_game_state, test_knowledge_state):
    """Test game graph fixture."""
    graph = DNDGameGraph("test_session_123")
    graph.add_player("throg")
    graph.add_player("elara")

    return graph


@pytest.fixture
def sample_game_config():
    """Sample game configuration for testing."""
    return {
        "max_players": 4,
        "max_turns": 100,
        "enable_challenges": [1, 2, 3, 4],
        "difficulty": "normal",
        "rules_version": "5e"
    }


@pytest.fixture
def sample_character_data():
    """Sample character data for testing."""
    return {
        "name": "Test Character",
        "character_class": "fighter",
        "level": 3,
        "hp": 25,
        "max_hp": 25,
        "abilities": {
            "strength": 16,
            "dexterity": 14,
            "constitution": 15,
            "intelligence": 10,
            "wisdom": 12,
            "charisma": 13
        },
        "skills": {
            "athletics": 5,
            "acrobatics": 4,
            "intimidation": 3
        }
    }


@pytest.fixture
def performance_metrics_sample():
    """Sample performance metrics for testing."""
    return {
        "response_time": 1.2,
        "memory_usage": 85.5,
        "cpu_usage": 45.2,
        "error_rate": 0.02,
        "throughput": 150
    }

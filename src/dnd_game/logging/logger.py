"""
Game logger for structured logging with persistence and query capabilities.
Supports the logging requirements for long campaigns, rulings, and self-awareness.
"""

import json
import uuid
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from ..models.game_state import GameEvent


class LogLevel(Enum):
    """Log levels for different types of events."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class LogEntry:
    """A structured log entry."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    session_id: str = ""
    turn: int = 0
    level: LogLevel = LogLevel.INFO
    event_type: str = ""  # "player_action", "gm_resolution", "state_update", "meta", "error"
    actor: str = ""  # Player name, "GM", "system", etc.
    message: str = ""
    context: Dict[str, Any] = field(default_factory=dict)  # Additional structured data
    reasoning_trace: Optional[Dict[str, Any]] = None  # For rulings and complex decisions
    state_diff: Optional[Dict[str, Any]] = None  # What changed in state
    visible_to: List[str] = field(default_factory=list)  # Knowledge visibility
    tags: List[str] = field(default_factory=list)  # For querying/filtering

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        data = {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "session_id": self.session_id,
            "turn": self.turn,
            "level": self.level.value,
            "event_type": self.event_type,
            "actor": self.actor,
            "message": self.message,
            "context": self.context,
            "visible_to": self.visible_to,
            "tags": self.tags
        }
        if self.reasoning_trace:
            data["reasoning_trace"] = self.reasoning_trace
        if self.state_diff:
            data["state_diff"] = self.state_diff
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LogEntry':
        """Create from dictionary (for deserialization)."""
        data_copy = data.copy()
        data_copy["timestamp"] = datetime.fromisoformat(data["timestamp"])
        data_copy["level"] = LogLevel(data["level"])
        return cls(**data_copy)


class GameLogger:
    """Main logger class for game sessions."""

    def __init__(self, session_id: str, log_dir: str = "logs"):
        self.session_id = session_id
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.log_file = self.log_dir / f"{session_id}.jsonl"
        self.current_turn = 0

    def log_event(self, event_type: str, actor: str, message: str,
                  context: Optional[Dict[str, Any]] = None,
                  reasoning_trace: Optional[Dict[str, Any]] = None,
                  state_diff: Optional[Dict[str, Any]] = None,
                  visible_to: Optional[List[str]] = None,
                  tags: Optional[List[str]] = None,
                  level: LogLevel = LogLevel.INFO) -> LogEntry:
        """Log a game event with full context."""

        entry = LogEntry(
            session_id=self.session_id,
            turn=self.current_turn,
            level=level,
            event_type=event_type,
            actor=actor,
            message=message,
            context=context or {},
            reasoning_trace=reasoning_trace,
            state_diff=state_diff,
            visible_to=visible_to or [],
            tags=tags or []
        )

        # Write to file immediately
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry.to_dict(), ensure_ascii=False) + '\n')

        return entry

    def log_player_action(self, player_name: str, action: str,
                         context: Optional[Dict[str, Any]] = None) -> LogEntry:
        """Log a player action."""
        return self.log_event(
            event_type="player_action",
            actor=player_name,
            message=f"Player action: {action}",
            context={"action": action, **(context or {})},
            visible_to=["GM", player_name]  # GM sees everything, player sees their own action
        )

    def log_gm_resolution(self, resolution: str, reasoning_trace: Dict[str, Any],
                         state_diff: Optional[Dict[str, Any]] = None,
                         visible_to: Optional[List[str]] = None) -> LogEntry:
        """Log a GM resolution with reasoning trace."""
        return self.log_event(
            event_type="gm_resolution",
            actor="GM",
            message=f"GM resolution: {resolution}",
            context={"resolution": resolution},
            reasoning_trace=reasoning_trace,
            state_diff=state_diff,
            visible_to=visible_to or ["all"],  # Default visible to all unless specified
            tags=["ruling"] if reasoning_trace.get("is_ruling") else []
        )

    def log_state_update(self, description: str, state_diff: Dict[str, Any]) -> LogEntry:
        """Log a state update."""
        return self.log_event(
            event_type="state_update",
            actor="system",
            message=f"State update: {description}",
            state_diff=state_diff,
            visible_to=["GM"]  # Only GM sees internal state changes
        )

    def log_meta_event(self, message: str, context: Optional[Dict[str, Any]] = None) -> LogEntry:
        """Log meta-level events (for self-awareness)."""
        return self.log_event(
            event_type="meta",
            actor="system",
            message=message,
            context=context or {},
            tags=["meta", "self_awareness"]
        )

    def advance_turn(self) -> None:
        """Advance to the next turn."""
        self.current_turn += 1

    def get_recent_logs(self, n: int = 10) -> List[LogEntry]:
        """Get the N most recent log entries."""
        if not self.log_file.exists():
            return []

        entries = []
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    entries.append(LogEntry.from_dict(data))

        return entries[-n:] if len(entries) >= n else entries

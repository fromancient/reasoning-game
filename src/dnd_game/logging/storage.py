"""
Log storage and querying system.
Provides persistence and replayability for game sessions.
"""

import json
from typing import List, Dict, Optional, Any, Iterator
from pathlib import Path
from datetime import datetime

from .logger import LogEntry, LogLevel


class LogQuery:
    """Query builder for filtering log entries."""

    def __init__(self):
        self.filters = {}

    def by_event_type(self, event_type: str) -> 'LogQuery':
        self.filters['event_type'] = event_type
        return self

    def by_actor(self, actor: str) -> 'LogQuery':
        self.filters['actor'] = actor
        return self

    def by_turn_range(self, min_turn: Optional[int] = None, max_turn: Optional[int] = None) -> 'LogQuery':
        if min_turn is not None:
            self.filters['min_turn'] = min_turn
        if max_turn is not None:
            self.filters['max_turn'] = max_turn
        return self

    def by_tags(self, tags: List[str]) -> 'LogQuery':
        self.filters['tags'] = tags
        return self

    def by_visible_to(self, character: str) -> 'LogQuery':
        self.filters['visible_to'] = character
        return self

    def by_time_range(self, start: Optional[datetime] = None, end: Optional[datetime] = None) -> 'LogQuery':
        if start:
            self.filters['start_time'] = start
        if end:
            self.filters['end_time'] = end
        return self

    def matches(self, entry: LogEntry) -> bool:
        """Check if a log entry matches this query."""
        if 'event_type' in self.filters and entry.event_type != self.filters['event_type']:
            return False
        if 'actor' in self.filters and entry.actor != self.filters['actor']:
            return False
        if 'min_turn' in self.filters and entry.turn < self.filters['min_turn']:
            return False
        if 'max_turn' in self.filters and entry.turn > self.filters['max_turn']:
            return False
        if 'tags' in self.filters:
            required_tags = set(self.filters['tags'])
            entry_tags = set(entry.tags)
            if not required_tags.issubset(entry_tags):
                return False
        if 'visible_to' in self.filters:
            if self.filters['visible_to'] not in entry.visible_to and 'all' not in entry.visible_to:
                return False
        if 'start_time' in self.filters and entry.timestamp < self.filters['start_time']:
            return False
        if 'end_time' in self.filters and entry.timestamp > self.filters['end_time']:
            return False
        return True


class JSONLStorage:
    """JSONL-based storage for log entries."""

    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

    def get_session_file(self, session_id: str) -> Path:
        """Get the log file path for a session."""
        return self.log_dir / f"{session_id}.jsonl"

    def save_entry(self, session_id: str, entry: LogEntry) -> None:
        """Save a log entry to storage."""
        log_file = self.get_session_file(session_id)
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry.to_dict(), ensure_ascii=False) + '\n')

    def load_session_logs(self, session_id: str) -> List[LogEntry]:
        """Load all log entries for a session."""
        log_file = self.get_session_file(session_id)
        if not log_file.exists():
            return []

        entries = []
        with open(log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    entries.append(LogEntry.from_dict(data))
        return entries

    def query_logs(self, session_id: str, query: LogQuery) -> List[LogEntry]:
        """Query log entries for a session."""
        all_entries = self.load_session_logs(session_id)
        return [entry for entry in all_entries if query.matches(entry)]

    def get_sessions(self) -> List[str]:
        """Get list of all session IDs."""
        if not self.log_dir.exists():
            return []
        return [f.stem for f in self.log_dir.glob("*.jsonl")]

    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """Get a summary of a session's logs."""
        entries = self.load_session_logs(session_id)
        if not entries:
            return {"session_id": session_id, "total_entries": 0}

        return {
            "session_id": session_id,
            "total_entries": len(entries),
            "turns": max((e.turn for e in entries), default=0),
            "start_time": min((e.timestamp for e in entries)).isoformat(),
            "end_time": max((e.timestamp for e in entries)).isoformat(),
            "event_types": list(set(e.event_type for e in entries)),
            "actors": list(set(e.actor for e in entries))
        }

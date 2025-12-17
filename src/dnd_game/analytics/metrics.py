"""
Performance metrics collection and tracking for the D&D simulation.
"""

from typing import Dict, List, Optional, Any, Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import defaultdict
import statistics


@dataclass
class GameMetrics:
    """Comprehensive game session metrics."""
    session_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    total_turns: int = 0
    total_actions: int = 0
    total_events: int = 0

    # Performance metrics
    average_response_time: float = 0.0
    max_response_time: float = 0.0
    min_response_time: float = float('inf')

    # Game flow metrics
    player_turns: Dict[str, int] = field(default_factory=dict)
    action_types: Counter[str] = field(default_factory=Counter)
    event_types: Counter[str] = field(default_factory=Counter)

    # Context engineering metrics
    memory_operations: int = 0
    context_prunings: int = 0
    summarizations: int = 0
    knowledge_updates: int = 0

    # Challenge-specific metrics
    rulings_made: int = 0
    rulings_challenged: int = 0
    perspective_filters_applied: int = 0
    self_reflection_events: int = 0

    # Error tracking
    errors_encountered: int = 0
    error_types: Counter[str] = field(default_factory=Counter)

    # Quality metrics
    average_narration_length: float = 0.0
    reasoning_trace_completeness: float = 0.0
    player_satisfaction_estimate: float = 0.0  # Would be calculated from engagement metrics

    def __post_init__(self):
        if not self.end_time:
            self.end_time = datetime.now()

    @property
    def duration(self) -> timedelta:
        """Calculate session duration."""
        end = self.end_time or datetime.now()
        return end - self.start_time

    @property
    def actions_per_turn(self) -> float:
        """Calculate average actions per turn."""
        return self.total_actions / max(self.total_turns, 1)

    @property
    def events_per_turn(self) -> float:
        """Calculate average events per turn."""
        return self.total_events / max(self.total_turns, 1)

    def record_response_time(self, response_time: float):
        """Record a response time measurement."""
        self.average_response_time = (
            (self.average_response_time * (self.total_actions - 1) + response_time) / self.total_actions
            if self.total_actions > 1 else response_time
        )
        self.max_response_time = max(self.max_response_time, response_time)
        self.min_response_time = min(self.min_response_time, response_time)

    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary for serialization."""
        return {
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": self.duration.total_seconds(),
            "total_turns": self.total_turns,
            "total_actions": self.total_actions,
            "total_events": self.total_events,
            "average_response_time": self.average_response_time,
            "max_response_time": self.max_response_time,
            "min_response_time": self.min_response_time,
            "actions_per_turn": self.actions_per_turn,
            "events_per_turn": self.events_per_turn,
            "player_turns": dict(self.player_turns),
            "action_types": dict(self.action_types),
            "event_types": dict(self.event_types),
            "memory_operations": self.memory_operations,
            "context_prunings": self.context_prunings,
            "summarizations": self.summarizations,
            "knowledge_updates": self.knowledge_updates,
            "rulings_made": self.rulings_made,
            "rulings_challenged": self.rulings_challenged,
            "perspective_filters_applied": self.perspective_filters_applied,
            "self_reflection_events": self.self_reflection_events,
            "errors_encountered": self.errors_encountered,
            "error_types": dict(self.error_types)
        }


@dataclass
class AgentMetrics:
    """Detailed metrics for individual agents (GM, Players)."""
    agent_name: str
    agent_type: str  # "gm", "player", "npc"
    session_id: str

    # Performance metrics
    total_actions: int = 0
    successful_actions: int = 0
    failed_actions: int = 0
    response_times: List[float] = field(default_factory=list)

    # Behavior patterns
    action_patterns: Counter[str] = field(default_factory=Counter)
    decision_confidence: List[float] = field(default_factory=list)  # 0-1 scale
    risk_assessment: List[float] = field(default_factory=list)  # 0-1 scale

    # Context engineering specific
    context_queries: int = 0
    memory_accesses: int = 0
    reasoning_complexity: List[float] = field(default_factory=list)

    # Quality metrics
    narration_quality: List[float] = field(default_factory=list)  # 1-5 scale
    consistency_score: float = 1.0

    # Error tracking
    errors_caused: int = 0
    error_recovery_attempts: int = 0

    @property
    def success_rate(self) -> float:
        """Calculate action success rate."""
        total = self.total_actions
        return self.successful_actions / max(total, 1)

    @property
    def average_response_time(self) -> float:
        """Calculate average response time."""
        return statistics.mean(self.response_times) if self.response_times else 0.0

    @property
    def average_decision_confidence(self) -> float:
        """Calculate average decision confidence."""
        return statistics.mean(self.decision_confidence) if self.decision_confidence else 0.0

    @property
    def average_risk_assessment(self) -> float:
        """Calculate average risk assessment."""
        return statistics.mean(self.risk_assessment) if self.risk_assessment else 0.0

    def record_action(self, action_type: str, success: bool, response_time: float,
                     confidence: float = 0.5, risk: float = 0.5):
        """Record an action and its outcomes."""
        self.total_actions += 1
        if success:
            self.successful_actions += 1
        else:
            self.failed_actions += 1

        self.action_patterns[action_type] += 1
        self.response_times.append(response_time)
        self.decision_confidence.append(confidence)
        self.risk_assessment.append(risk)


class PerformanceTracker:
    """Real-time performance tracking and alerting."""

    def __init__(self):
        self.active_sessions: Dict[str, GameMetrics] = {}
        self.agent_metrics: Dict[str, AgentMetrics] = {}
        self.alerts: List[Dict[str, Any]] = []

        # Performance thresholds
        self.slow_response_threshold = 5.0  # seconds
        self.error_rate_threshold = 0.1  # 10%
        self.memory_pressure_threshold = 0.8  # 80% capacity

    def start_session_tracking(self, session_id: str) -> GameMetrics:
        """Start tracking a new game session."""
        metrics = GameMetrics(session_id=session_id, start_time=datetime.now())
        self.active_sessions[session_id] = metrics
        return metrics

    def end_session_tracking(self, session_id: str):
        """End tracking for a game session."""
        if session_id in self.active_sessions:
            self.active_sessions[session_id].end_time = datetime.now()

    def record_action(self, session_id: str, agent_name: str, action_type: str,
                     success: bool, response_time: float, **kwargs):
        """Record an action and check for performance issues."""

        # Update game metrics
        if session_id in self.active_sessions:
            metrics = self.active_sessions[session_id]
            metrics.total_actions += 1
            metrics.action_types[action_type] += 1
            metrics.record_response_time(response_time)

            # Check for slow responses
            if response_time > self.slow_response_threshold:
                self._add_alert(session_id, "slow_response",
                               f"Slow response: {response_time:.2f}s for {action_type}")

        # Update agent metrics
        agent_key = f"{session_id}:{agent_name}"
        if agent_key not in self.agent_metrics:
            self.agent_metrics[agent_key] = AgentMetrics(
                agent_name=agent_name,
                agent_type="player" if agent_name != "GM" else "gm",
                session_id=session_id
            )

        agent_metrics = self.agent_metrics[agent_key]
        agent_metrics.record_action(
            action_type, success, response_time,
            kwargs.get('confidence', 0.5),
            kwargs.get('risk', 0.5)
        )

        # Check agent performance
        if agent_metrics.success_rate < 0.3 and agent_metrics.total_actions > 10:
            self._add_alert(session_id, "low_success_rate",
                           f"Agent {agent_name} has low success rate: {agent_metrics.success_rate:.2%}")

    def get_session_metrics(self, session_id: str) -> Optional[GameMetrics]:
        """Get metrics for a session."""
        return self.active_sessions.get(session_id)

    def get_agent_metrics(self, session_id: str, agent_name: str) -> Optional[AgentMetrics]:
        """Get metrics for a specific agent."""
        agent_key = f"{session_id}:{agent_name}"
        return self.agent_metrics.get(agent_key)

    def get_recent_alerts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent performance alerts."""
        return self.alerts[-limit:] if self.alerts else []

    def _add_alert(self, session_id: str, alert_type: str, message: str):
        """Add a performance alert."""
        alert = {
            "session_id": session_id,
            "type": alert_type,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        self.alerts.append(alert)

        # Keep only last 100 alerts
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-100:]

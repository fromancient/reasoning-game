"""
Prometheus metrics collection for the D&D simulation.
Provides comprehensive monitoring of game performance and health.
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import time
import psutil
from prometheus_client import (
    Counter, Gauge, Histogram, Summary, CollectorRegistry,
    generate_latest, CONTENT_TYPE_LATEST
)


class MetricsCollector:
    """Central metrics collection system."""

    def __init__(self, registry: Optional[CollectorRegistry] = None):
        self.registry = registry or CollectorRegistry()

        # Game metrics
        self.active_sessions = Gauge(
            'dnd_active_sessions',
            'Number of currently active game sessions',
            registry=self.registry
        )

        self.total_sessions_created = Counter(
            'dnd_sessions_created_total',
            'Total number of game sessions created',
            registry=self.registry
        )

        self.game_turns_total = Counter(
            'dnd_game_turns_total',
            'Total number of game turns processed',
            ['session_id'],
            registry=self.registry
        )

        # API metrics
        self.api_requests_total = Counter(
            'dnd_api_requests_total',
            'Total number of API requests',
            ['method', 'endpoint', 'status'],
            registry=self.registry
        )

        self.api_request_duration = Histogram(
            'dnd_api_request_duration_seconds',
            'API request duration in seconds',
            ['method', 'endpoint'],
            registry=self.registry
        )

        # Agent performance metrics
        self.agent_actions_total = Counter(
            'dnd_agent_actions_total',
            'Total number of agent actions',
            ['agent_type', 'action_type', 'success'],
            registry=self.registry
        )

        self.agent_response_time = Histogram(
            'dnd_agent_response_time_seconds',
            'Agent response time in seconds',
            ['agent_type', 'action_type'],
            registry=self.registry
        )

        # Context engineering metrics
        self.memory_operations_total = Counter(
            'dnd_memory_operations_total',
            'Total memory operations (summarization, pruning, etc.)',
            ['operation_type'],
            registry=self.registry
        )

        self.knowledge_updates_total = Counter(
            'dnd_knowledge_updates_total',
            'Total knowledge state updates',
            ['update_type'],
            registry=self.registry
        )

        # Challenge metrics
        self.challenge_completions_total = Counter(
            'dnd_challenge_completions_total',
            'Total challenge completions',
            ['challenge_number', 'success'],
            registry=self.registry
        )

        # System metrics
        self.cpu_usage = Gauge(
            'dnd_cpu_usage_percent',
            'Current CPU usage percentage',
            registry=self.registry
        )

        self.memory_usage = Gauge(
            'dnd_memory_usage_bytes',
            'Current memory usage in bytes',
            registry=self.registry
        )

        self.active_connections = Gauge(
            'dnd_active_connections',
            'Number of active connections',
            registry=self.registry
        )

        # Error metrics
        self.errors_total = Counter(
            'dnd_errors_total',
            'Total number of errors',
            ['error_type', 'component'],
            registry=self.registry
        )

    def record_game_session_created(self):
        """Record a new game session creation."""
        self.total_sessions_created.inc()
        self.active_sessions.inc()

    def record_game_session_ended(self):
        """Record a game session ending."""
        self.active_sessions.dec()

    def record_game_turn(self, session_id: str):
        """Record a game turn completion."""
        self.game_turns_total.labels(session_id=session_id).inc()

    def record_api_request(self, method: str, endpoint: str, status: int, duration: float):
        """Record an API request."""
        self.api_requests_total.labels(
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        self.api_request_duration.labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)

    def record_agent_action(self, agent_type: str, action_type: str,
                           success: bool, response_time: float):
        """Record an agent action."""
        self.agent_actions_total.labels(
            agent_type=agent_type,
            action_type=action_type,
            success=str(success)
        ).inc()

        self.agent_response_time.labels(
            agent_type=agent_type,
            action_type=action_type
        ).observe(response_time)

    def record_memory_operation(self, operation_type: str):
        """Record a memory operation."""
        self.memory_operations_total.labels(operation_type=operation_type).inc()

    def record_knowledge_update(self, update_type: str):
        """Record a knowledge update."""
        self.knowledge_updates_total.labels(update_type=update_type).inc()

    def record_challenge_completion(self, challenge_number: int, success: bool):
        """Record a challenge completion."""
        self.challenge_completions_total.labels(
            challenge_number=str(challenge_number),
            success=str(success)
        ).inc()

    def record_error(self, error_type: str, component: str):
        """Record an error."""
        self.errors_total.labels(
            error_type=error_type,
            component=component
        ).inc()

    def update_system_metrics(self):
        """Update system resource metrics."""
        self.cpu_usage.set(psutil.cpu_percent(interval=1))
        self.memory_usage.set(psutil.virtual_memory().used)

    def get_metrics(self) -> str:
        """Get all metrics in Prometheus format."""
        return generate_latest(self.registry).decode('utf-8')

    def get_metrics_dict(self) -> Dict[str, Any]:
        """Get metrics as a dictionary for JSON responses."""
        # This would parse the Prometheus format into a dict
        # Simplified implementation
        return {
            "timestamp": datetime.now().isoformat(),
            "active_sessions": self.active_sessions._value,
            "total_sessions_created": self.total_sessions_created._value,
            "cpu_usage": self.cpu_usage._value,
            "memory_usage": self.memory_usage._value,
            "errors_total": self.errors_total._value
        }


@dataclass
class GameMetrics:
    """Detailed game session metrics."""
    session_id: str
    duration_seconds: float
    total_turns: int
    total_actions: int
    average_response_time: float
    player_participation: Dict[str, int]
    challenge_completion: Dict[int, bool]
    memory_efficiency: float
    error_rate: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "duration_seconds": self.duration_seconds,
            "total_turns": self.total_turns,
            "total_actions": self.total_actions,
            "average_response_time": self.average_response_time,
            "player_participation": self.player_participation,
            "challenge_completion": self.challenge_completion,
            "memory_efficiency": self.memory_efficiency,
            "error_rate": self.error_rate
        }


@dataclass
class APIMetrics:
    """API performance metrics."""
    total_requests: int
    average_response_time: float
    error_rate: float
    requests_by_endpoint: Dict[str, int]
    requests_by_method: Dict[str, int]
    peak_concurrent_requests: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_requests": self.total_requests,
            "average_response_time": self.average_response_time,
            "error_rate": self.error_rate,
            "requests_by_endpoint": self.requests_by_endpoint,
            "requests_by_method": self.requests_by_method,
            "peak_concurrent_requests": self.peak_concurrent_requests
        }


# Global metrics collector instance
metrics_collector = MetricsCollector()

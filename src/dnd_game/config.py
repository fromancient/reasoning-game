"""
Advanced configuration management for the D&D simulation system.
Supports multiple environments, secrets management, and feature flags.
"""

import os
from typing import Optional, List, Dict, Any
from pathlib import Path
from pydantic import BaseSettings, Field
from pydantic.types import SecretStr


class DatabaseConfig(BaseSettings):
    """Database configuration with connection pooling."""
    url: str = Field(default="sqlite+aiosqlite:///./dnd_game.db")
    pool_size: int = Field(default=10)
    max_overflow: int = Field(default=20)
    pool_timeout: float = Field(default=30.0)
    pool_recycle: int = Field(default=3600)
    echo: bool = Field(default=False)

    class Config:
        env_prefix = "DB_"


class RedisConfig(BaseSettings):
    """Redis configuration for caching and sessions."""
    url: str = Field(default="redis://localhost:6379")
    db: int = Field(default=0)
    password: Optional[SecretStr] = None
    socket_timeout: float = Field(default=5.0)
    socket_connect_timeout: float = Field(default=5.0)

    class Config:
        env_prefix = "REDIS_"


class LLMConfig(BaseSettings):
    """LLM configuration with provider fallbacks."""
    openai_api_key: Optional[SecretStr] = Field(default=None)
    anthropic_api_key: Optional[SecretStr] = None
    default_provider: str = Field(default="openai")
    temperature: float = Field(default=0.7)
    max_tokens: int = Field(default=4000)
    request_timeout: float = Field(default=60.0)
    max_retries: int = Field(default=3)
    retry_delay: float = Field(default=1.0)

    # Model configurations
    openai_model: str = Field(default="gpt-4o-mini")
    anthropic_model: str = Field(default="claude-3-sonnet-20240229")

    class Config:
        env_prefix = "LLM_"


class LoggingConfig(BaseSettings):
    """Advanced logging configuration."""
    level: str = Field(default="INFO")
    format: str = Field(default="json")
    file_path: Optional[str] = Field(default="./logs/dnd_game.log")
    max_file_size: str = Field(default="10 MB")
    retention: str = Field(default="7 days")
    enable_structlog: bool = Field(default=True)

    # Performance logging
    enable_performance_logs: bool = Field(default=True)
    slow_query_threshold: float = Field(default=1.0)

    class Config:
        env_prefix = "LOG_"


class GameConfig(BaseSettings):
    """Game-specific configuration."""
    max_players: int = Field(default=6)
    max_sessions: int = Field(default=100)
    session_timeout: int = Field(default=3600)  # 1 hour
    max_turns_per_session: int = Field(default=1000)
    enable_auto_save: bool = Field(default=True)
    save_interval: int = Field(default=10)  # turns

    # Memory management
    memory_window_size: int = Field(default=15)
    summary_trigger_turns: int = Field(default=10)
    max_context_tokens: int = Field(default=8000)

    # Challenge configurations
    enable_challenge_1: bool = Field(default=True)
    enable_challenge_2: bool = Field(default=True)
    enable_challenge_3: bool = Field(default=True)
    enable_challenge_4: bool = Field(default=True)

    class Config:
        env_prefix = "GAME_"


class APIConfig(BaseSettings):
    """API server configuration."""
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    workers: int = Field(default=1)
    cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"])
    enable_cors: bool = Field(default=True)
    enable_docs: bool = Field(default=True)
    enable_metrics: bool = Field(default=True)

    class Config:
        env_prefix = "API_"


class FeatureFlags(BaseSettings):
    """Feature flags for experimental features."""
    enable_campaign_persistence: bool = Field(default=False)
    enable_character_creation: bool = Field(default=False)
    enable_multi_session_support: bool = Field(default=False)
    enable_voice_narration: bool = Field(default=False)
    enable_advanced_combat: bool = Field(default=False)
    enable_magic_system: bool = Field(default=False)
    enable_quest_system: bool = Field(default=True)

    class Config:
        env_prefix = "FEATURE_"


class MonitoringConfig(BaseSettings):
    """Monitoring and observability configuration."""
    enable_prometheus: bool = Field(default=False)
    prometheus_port: int = Field(default=9090)
    enable_health_checks: bool = Field(default=True)
    health_check_interval: int = Field(default=30)
    enable_tracing: bool = Field(default=False)
    tracing_service: str = Field(default="jaeger")
    tracing_endpoint: Optional[str] = None

    class Config:
        env_prefix = "MONITOR_"


class Settings(BaseSettings):
    """Main application settings aggregating all configurations."""

    # Environment
    environment: str = Field(default="development")
    debug: bool = Field(default=False)
    secret_key: SecretStr = Field(default_factory=lambda: SecretStr(os.urandom(32).hex()))

    # Paths
    base_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent)
    data_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "data")
    logs_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "logs")
    saves_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "saves")

    # Sub-configurations
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    game: GameConfig = Field(default_factory=GameConfig)
    api: APIConfig = Field(default_factory=APIConfig)
    features: FeatureFlags = Field(default_factory=FeatureFlags)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)

    def __init__(self, **data):
        super().__init__(**data)
        # Ensure directories exist
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        self.saves_dir.mkdir(exist_ok=True)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()

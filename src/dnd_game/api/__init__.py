"""
REST API for the D&D simulation.
Provides endpoints for game management, player interaction, and log viewing.
"""

from .routes import app

__all__ = ["app"]

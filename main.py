#!/usr/bin/env python3
"""
Main entry point for the D&D Multi-Agent Simulation.
Runs the FastAPI server for the game API.
"""

import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.dnd_game.api.routes import app

if __name__ == "__main__":
    print("Starting D&D Multi-Agent Simulation API...")
    print("API will be available at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

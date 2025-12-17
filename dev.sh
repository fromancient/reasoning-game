#!/bin/bash

# D&D Multi-Agent Simulation - Development Startup Script
# Quick way to start the development environment

set -e

echo "🚀 Starting D&D Multi-Agent Simulation (Development Mode)"
echo "======================================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Python virtual environment not found. Run ./install.sh first."
    exit 1
fi

# Activate virtual environment
echo "🐍 Activating Python virtual environment..."
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from template..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "📝 Created .env from template. Please add your API keys!"
    else
        echo "❌ Neither .env nor .env.example found. Run ./install.sh first."
        exit 1
    fi
fi

# Start backend in background
echo "🖥️  Starting backend server..."
python main.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Check if backend is running
if kill -0 $BACKEND_PID 2>/dev/null; then
    echo "✅ Backend started successfully (PID: $BACKEND_PID)"
else
    echo "❌ Backend failed to start"
    exit 1
fi

# Start frontend in background
echo "🌐 Starting frontend development server..."
cd frontend
npm run dev &
FRONTEND_PID=$!

# Wait for frontend to start
sleep 5

cd ..

echo ""
echo "🎉 Development servers started!"
echo ""
echo "📊 Services:"
echo "   • Backend API:  http://localhost:8000"
echo "   • API Docs:     http://localhost:8000/docs"
echo "   • Frontend:     http://localhost:3000"
echo "   • Health Check: http://localhost:8000/health"
echo ""
echo "🛑 To stop all services:"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo "   or press Ctrl+C"
echo ""
echo "📝 Edit your .env file to configure API keys and settings"
echo ""

# Wait for user interrupt
trap "echo '🛑 Shutting down...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT

# Keep script running
wait

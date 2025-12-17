#!/bin/bash

# D&D Multi-Agent Simulation - Installation Script
# This script sets up the complete development environment

set -e

echo "🧙 D&D Multi-Agent Simulation Setup"
echo "=================================="

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker not found. You can still run without Docker, but some features will be limited."
fi

echo "✅ Prerequisites check passed"

# Setup Python environment
echo "🐍 Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Setup environment variables
echo "🔧 Setting up environment variables..."
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "📝 Created .env file from template. Please edit it with your API keys."
    else
        echo "⚠️  .env.example not found. Creating basic .env file..."
        cat > .env << EOF
# Basic configuration - edit with your API keys
OPENAI_API_KEY=your_openai_api_key_here
ENVIRONMENT=development
DEBUG=true
DATABASE_URL=sqlite+aiosqlite:///./dnd_game.db
REDIS_URL=redis://localhost:6379
API_HOST=0.0.0.0
API_PORT=8000
EOF
        echo "📝 Created basic .env file. Please add your OpenAI API key."
    fi
else
    echo "📝 .env file already exists"
fi

# Setup frontend
echo "🌐 Setting up frontend..."
cd frontend
npm install
cd ..

# Create necessary directories
echo "📁 Creating project directories..."
mkdir -p logs saves data

# Setup database (if using local)
echo "🗄️ Setting up database..."
if command -v docker &> /dev/null; then
    echo "🐳 Starting database services with Docker..."
    docker-compose up -d postgres redis
    echo "⏳ Waiting for database to be ready..."
    sleep 10
fi

# Run database migrations
echo "🛠️ Running database migrations..."
alembic upgrade head

# Final setup message
echo ""
echo "🎉 Setup complete!"
echo ""
echo "🚀 To start the development environment:"
echo ""
echo "1. Backend:"
echo "   source venv/bin/activate"
echo "   python main.py"
echo ""
echo "2. Frontend (in another terminal):"
echo "   cd frontend && npm run dev"
echo ""
echo "3. Open http://localhost:3000 in your browser"
echo ""
echo "📚 Documentation: README.md"
echo "🔧 Configuration: .env"
echo "🐳 Docker services: docker-compose up -d"
echo ""
echo "Happy adventuring! 🛡️⚔️🧙"

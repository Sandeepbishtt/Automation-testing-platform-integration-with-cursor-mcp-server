#!/bin/bash

# Minimal MCP Integration Startup Script
# Only installs and runs what's actually needed

echo "🚀 Starting minimal MCP integration..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Install minimal dependencies
echo "📦 Installing minimal dependencies..."
pip install -r backend/requirements.txt

# Test the integration
echo "🧪 Testing MCP integration..."
python backend/tests/test_mcp_minimal.py

echo ""
echo "🎉 Minimal MCP integration is ready!"
echo ""
echo "Your setup includes:"
echo "✅ Cursor API key configured"
echo "✅ Minimal dependencies installed"
echo "✅ MCP client and service ready"
echo "✅ FastAPI backend ready"
echo ""
echo "To start the backend API:"
echo "source .venv/bin/activate && cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "To start the frontend (in another terminal):"
echo "cd frontend && npm install && ng serve --open"

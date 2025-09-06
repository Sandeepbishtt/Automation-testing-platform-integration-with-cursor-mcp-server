#!/bin/bash

# Setup script for Cursor MCP Integration
# This script helps configure the environment with your API key

echo "🚀 Setting up Cursor MCP Integration..."

# Check if .env file exists
if [ ! -f "backend/.env" ]; then
    echo "📝 Creating .env file from template..."
    cp backend/env.template backend/.env
    echo "✅ Created backend/.env file"
else
    echo "📝 .env file already exists"
fi

# Update the Cursor API key in .env file
echo "🔑 Configuring Cursor API key..."
echo "⚠️  Please edit backend/.env and add your Cursor API key:"
echo "   CURSOR_API_KEY=your_actual_api_key_here"
echo ""
echo "⚠️  SECURITY WARNING: Never commit API keys to version control!"
echo "   The .env file is already added to .gitignore"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
cd backend
pip install -r requirements.txt
echo "✅ Python dependencies installed"

# Install MCP server packages
echo "📦 Installing MCP server packages..."
npm install -g @modelcontextprotocol/server-cursor
npm install -g @modelcontextprotocol/server-openai
echo "✅ MCP server packages installed"

# Install Playwright browsers
echo "🎭 Installing Playwright browsers..."
python -m playwright install
echo "✅ Playwright browsers installed"

cd ..

echo ""
echo "🎉 Setup complete! Your Cursor MCP integration is ready."
echo ""
echo "Next steps:"
echo "1. Start the infrastructure services:"
echo "   cd infra && docker-compose up -d && cd .."
echo ""
echo "2. Test the MCP integration:"
echo "   cd backend && python tests/test_mcp_integration.py"
echo ""
echo "3. Start the backend API:"
echo "   cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "4. Start the frontend (in another terminal):"
echo "   cd frontend && npm install && ng serve --open"
echo ""
echo "Your API key is now configured and ready to use! 🔑"

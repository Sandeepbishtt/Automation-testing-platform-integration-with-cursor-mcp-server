#!/bin/bash

echo "🚀 Setting up AI Testing Platform..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose found"

# Start infrastructure services
echo "🐳 Starting infrastructure services..."
cd infra
docker-compose up -d
cd ..

# Check if services are running
echo "🔍 Checking if services are running..."
sleep 10
docker-compose -f infra/docker-compose.yml ps

# Create Python virtual environment
echo "🐍 Setting up Python virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

# Upgrade pip
pip install -U pip

# Install CPU-only PyTorch first (for better compatibility)
echo "📦 Installing CPU-only PyTorch..."
pip install --pre torch --index-url https://download.pytorch.org/whl/cpu

# Install other requirements
echo "📦 Installing Python requirements..."
pip install -r backend/requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
python -m playwright install

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source .venv/bin/activate"
echo "2. Test embeddings: cd backend && python tests/test_embeddings_qdrant.py"
echo "3. Test LLM: python tests/test_small_llm.py"
echo "4. Start Angular: cd frontend && ng serve"

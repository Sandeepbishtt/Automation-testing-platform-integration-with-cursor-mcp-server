# 🚀 Quick Start Guide

Get your AI Testing Platform running in 5 minutes!

## Prerequisites Check

First, ensure you have the required tools:

```bash
# Check Docker
docker --version
docker-compose --version

# Check Python
python3 --version

# Check Node.js
node --version
npm --version
```

## Step 1: Start Infrastructure

```bash
# Start all services (Postgres, Qdrant, MinIO, Redis)
cd infra
docker-compose up -d
cd ..

# Verify services are running
docker-compose -f infra/docker-compose.yml ps
```

## Step 2: Setup Python Environment

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install CPU-only PyTorch first
pip install --pre torch --index-url https://download.pytorch.org/whl/cpu

# Install all requirements
pip install -r backend/requirements.txt

# Install Playwright browsers
python -m playwright install
```

## Step 3: Verify Everything Works

```bash
# Run comprehensive verification
python verify_setup.py
```

This will test:
- ✅ Docker services
- ✅ Port accessibility
- ✅ Python dependencies
- ✅ Embeddings & Qdrant
- ✅ Small LLM generation
- ✅ Playwright test runner

## Step 4: Start the Application

```bash
# Terminal 1: Start Backend API
cd backend
source ../.venv/bin/activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start Frontend
cd frontend
ng serve --open
```

## Step 5: Test the Platform

1. **Backend API**: Visit `http://localhost:8000`
   - Health check: `http://localhost:8000/health`

2. **Frontend**: Visit `http://localhost:4200`
   - Configure test parameters
   - Generate and run tests

## 🧪 Manual Testing

If you want to test components individually:

```bash
# Test embeddings and vector database
cd backend
source ../.venv/bin/activate
python tests/test_embeddings_qdrant.py

# Test small LLM
python tests/test_small_llm.py

# Test Playwright runner
python tests/test_runner_test.py
```

## 🔧 Troubleshooting

### Docker Issues
```bash
# Check Docker status
docker ps

# Restart services
cd infra
docker-compose down
docker-compose up -d
```

### Python Issues
```bash
# Reinstall virtual environment
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### Port Conflicts
If ports are already in use:
```bash
# Check what's using the ports
sudo lsof -i :5432  # PostgreSQL
sudo lsof -i :6333  # Qdrant
sudo lsof -i :9000  # MinIO
sudo lsof -i :6379  # Redis
```

## 📊 What's Running

| Service | URL | Purpose |
|---------|-----|---------|
| PostgreSQL | localhost:5432 | Database |
| Qdrant | localhost:6333 | Vector Database |
| MinIO | localhost:9000 | Object Storage |
| Redis | localhost:6379 | Cache/Queue |
| FastAPI | localhost:8000 | Backend API |
| Angular | localhost:4200 | Frontend |

## 🎯 Next Steps

Once everything is running, you can:

1. **Analyze code diffs** - The system will automatically detect changes
2. **Generate tests** - AI will create Playwright tests based on changes
3. **Run tests** - Execute tests in isolated containers
4. **View results** - See test results, screenshots, and videos

## 🆘 Need Help?

If you encounter issues:

1. Check the logs: `docker-compose -f infra/docker-compose.yml logs`
2. Run verification: `python verify_setup.py`
3. Check the full README.md for detailed troubleshooting

---

**🎉 You're all set!** Your AI Testing Platform is ready to automatically generate and run tests based on code changes.

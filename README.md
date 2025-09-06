# AI-Powered Testing Automation Platform with Cursor MCP Integration

An open-source platform that automatically generates and runs tests based on code changes using AI/ML techniques integrated with Cursor's Model Context Protocol (MCP) server.

## 🏗️ Architecture Overview

### Stack (Zero-budget, Open-source)
- **Backend**: Python + FastAPI
- **Frontend**: Angular (TypeScript)
- **Vector DB**: Qdrant (easy, open-source)
- **Embeddings**: sentence-transformers (all-MiniLM) - runs on CPU fine
- **LLM**: Cursor MCP Server (Model Context Protocol) - replaces local models
- **Orchestration**: Redis (background tasks)
- **Test Runner**: Playwright (Python) - UI automation inside Docker
- **Artifacts**: MinIO (S3-compatible) for screenshots/videos
- **Code Access**: Git + GitPython to clone repos and compute diffs

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.10/3.11
- Node.js (v18+)
- Git
- Cursor API Key (for MCP server integration)
- OpenAI API Key (optional, for fallback)

### 1. Clone and Setup
```bash
# Clone the repository
git clone <your-repo-url>
cd automate-testing-AI

# Run the automated setup script
./setup.sh
```

### 2. Manual Setup (if script fails)

#### Start Infrastructure Services
```bash
cd infra
docker-compose up -d
cd ..
```

#### Setup Python Environment (Minimal)
```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install minimal requirements (only what's needed for MCP)
pip install -r backend/requirements.txt
```

#### Setup Angular Frontend
```bash
cd frontend
npm install
ng serve --open
```

### 3. Verify Setup

#### Test Embeddings & Vector DB
```bash
cd backend
source ../.venv/bin/activate
python tests/test_embeddings_qdrant.py
```

#### Test Minimal MCP Integration
```bash
python backend/tests/test_mcp_minimal.py
```

#### Start Backend API
```bash
cd backend
source ../.venv/bin/activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📁 Project Structure

```
automate-testing-AI/
├── infra/                 # Docker Compose services
│   └── docker-compose.yml
├── backend/
│   ├── app/              # FastAPI application
│   │   ├── main.py       # API entry point
│   │   └── __init__.py
│   ├── runners/          # Playwright runner scripts (to create)
│   ├── requirements.txt
│   └── tests/            # Verification scripts
│       ├── test_embeddings_qdrant.py
│       └── test_small_llm.py
├── frontend/             # Angular application
│   ├── src/app/
│   │   ├── components/
│   │   │   ├── test-configuration/
│   │   │   └── test-results/
│   │   └── shared/
│   └── package.json
├── setup.sh              # Automated setup script
└── README.md
```

## 🔧 Services & Ports

| Service | Port | Purpose |
|---------|------|---------|
| Postgres | 5432 | Database |
| Qdrant | 6333 | Vector Database |
| MinIO | 9000 | Object Storage (S3-compatible) |
| Redis | 6379 | Task Queue |
| FastAPI | 8000 | Backend API |
| Angular | 4200 | Frontend Dev Server |

## 🧪 Testing the Setup

### 1. Infrastructure Health Check
```bash
docker-compose -f infra/docker-compose.yml ps
```

### 2. Embeddings Test
The `test_embeddings_qdrant.py` script should:
- Load sentence-transformers model
- Generate embeddings for sample code snippets
- Store in Qdrant vector database
- Perform semantic search

### 3. MCP Integration Test
The `test_mcp_integration.py` script should:
- Connect to Cursor MCP server
- Test tool discovery and execution
- Generate test code using MCP server
- Verify MCP client functionality

### 4. Frontend Test
- Navigate to `http://localhost:4200`
- Should see the test configuration form
- Can input repository details and generate tests

## 🔒 Security & Safety

### Important Rules
1. **Never run generated tests against production payment endpoints**
2. **Use sandbox/test credentials or mock payment APIs**
3. **Store secrets in .env files (never commit)**
4. **Run Playwright tests in ephemeral Docker containers**
5. **Delete containers after test runs**

### Environment Variables
Create a `.env` file in the backend directory:
```env
# Database
DATABASE_URL=postgresql://aiqa:aiqa_pass@localhost:5432/aiqa

# Vector DB
QDRANT_URL=http://localhost:6333

# Redis
REDIS_URL=redis://localhost:6379

# MinIO
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minio
MINIO_SECRET_KEY=minio123

# MCP Server Configuration
CURSOR_API_KEY=your_cursor_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# MCP Configuration File Path
MCP_CONFIG_FILE=config/mcp_config.json

# Optional: Hugging Face token for model downloads
HUGGINGFACE_TOKEN=your_token_here
```

## 🎯 Next Steps

After completing this setup, the next phase will include:

1. **Diff Analysis & Code Snippet Extraction**
   - GitPython for repository cloning and diff computation
   - AST parsing for different languages (JS/TS/Python)
   - Function extraction and selector/locator identification

2. **FastAPI Endpoints**
   - `/api/diff` - Analyze code changes
   - `/api/generate_tests` - Generate test code using MCP server
   - `/api/run_tests` - Execute tests with Playwright

3. **Enhanced MCP Integration**
   - Multiple MCP server support
   - Tool discovery and execution
   - Context-aware test creation
   - Fallback mechanisms

## 🐛 Troubleshooting

### Common Issues

1. **Docker services not starting**
   ```bash
   docker-compose -f infra/docker-compose.yml logs
   ```

2. **MCP server connection issues**
   ```bash
   # Check MCP server configuration
   cat backend/config/mcp_config.json
   
   # Test MCP connection
   python tests/test_mcp_integration.py
   ```

3. **API key configuration**
   ```bash
   # Ensure API keys are set in .env file
   grep -E "(CURSOR_API_KEY|OPENAI_API_KEY)" backend/.env
   ```

3. **Playwright browser installation**
   ```bash
   python -m playwright install
   ```

4. **Port conflicts**
   - Check if ports 5432, 6333, 9000, 6379 are available
   - Modify docker-compose.yml if needed

### GPU Support (Optional)
If you have an NVIDIA GPU:
```bash
# Install CUDA-enabled PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

4. **Playwright browser installation**
   ```bash
   python -m playwright install
   ```

5. **Port conflicts**
   - Check if ports 5432, 6333, 9000, 6379 are available
   - Modify docker-compose.yml if needed

### GPU Support (Not Required)
Since we're using MCP servers instead of local models, GPU support is not required. The MCP servers handle the heavy lifting remotely.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

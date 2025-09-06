# Cursor MCP Integration Documentation

## Overview

This document details the complete integration of Cursor MCP (Model Context Protocol) server into the automation testing platform, replacing the previous local LLM setup with a more robust and scalable solution.

## What Was Changed

### 1. **Removed Local LLM Dependencies**

**Before (Local LLM Setup):**
- Used HuggingFace Transformers with `distilgpt2` model
- Required PyTorch, CUDA support, and heavy model downloads
- Local inference with limited capabilities
- LangChain integration for prompt management

**After (Cursor MCP Integration):**
- Removed all local LLM dependencies
- Integrated with Cursor's MCP server for AI capabilities
- Lightweight client-server architecture
- Better scalability and performance

### 2. **New MCP Client Implementation**

Created `backend/app/services/mcp_client.py` with the following components:

#### **MCPTool Class**
```python
class MCPTool:
    def __init__(self, name: str, description: str, input_schema: dict):
        self.name = name
        self.description = description
        self.input_schema = input_schema
```

#### **MCPService Class**
```python
class MCPService:
    def __init__(self, config_file: str = None):
        self.config_file = config_file or "backend/config/mcp_config.json"
        self.servers = {}
        self.current_server = None
        self.is_initialized = False
```

**Key Features:**
- **Transport Support**: Both `stdio` and `sse` (Server-Sent Events) transports
- **Tool Discovery**: Automatic discovery of available MCP tools
- **Server Management**: Support for multiple MCP servers with fallback
- **Async Operations**: Full async/await support for non-blocking operations

### 3. **MCP Configuration System**

Created `backend/config/mcp_config.json`:

```json
{
  "mcp_servers": {
    "default": {
      "type": "stdio",
      "command": "npx",
      "args": ["@modelcontextprotocol/server-openai"],
      "env": {
        "OPENAI_API_KEY": "${OPENAI_API_KEY}"
      }
    },
    "cursor": {
      "type": "stdio", 
      "command": "npx",
      "args": ["@modelcontextprotocol/server-cursor"],
      "env": {
        "CURSOR_API_KEY": "${CURSOR_API_KEY}"
      }
    }
  },
  "default_server": "cursor",
  "fallback_server": "default"
}
```

**Configuration Features:**
- **Multiple Servers**: Support for different MCP server types
- **Environment Variables**: Secure API key management
- **Fallback Mechanism**: Automatic failover to backup servers
- **Flexible Setup**: Easy to add new MCP servers

### 4. **Updated Test Generator Service**

Modified `backend/app/services/test_generator.py`:

#### **Key Changes:**
- **Async Architecture**: Converted from synchronous to asynchronous operations
- **MCP Integration**: Replaced LangChain with MCP service calls
- **Simplified Dependencies**: Removed heavy ML libraries
- **Better Error Handling**: Improved error management and logging

#### **Before (LangChain + Local LLM):**
```python
def generate_tests(self, request: TestGenerationRequest) -> TestGenerationResponse:
    # LangChain pipeline with local model
    chain = LLMChain(llm=self.llm, prompt=self.prompt)
    result = chain.run(context)
    return self._parse_response(result)
```

#### **After (MCP Integration):**
```python
async def generate_tests(self, request: TestGenerationRequest) -> TestGenerationResponse:
    await self._ensure_initialized()
    
    # MCP service call
    result = await self.mcp_service.generate_test_code(prompt, context)
    return self._parse_response(result)
```

### 5. **API Endpoint Updates**

Modified `backend/app/api/test_generation.py`:

#### **New Features:**
- **Async Endpoints**: All endpoints now use async/await
- **MCP Server Selection**: Optional parameter to choose MCP server
- **Better Error Handling**: Improved error responses
- **Resource Management**: Proper cleanup of MCP connections

#### **Updated Request Model:**
```python
class TestGenerationRequestModel(BaseModel):
    # ... existing fields ...
    mcp_server: Optional[str] = None  # New field for server selection
```

#### **Updated Response Model:**
```python
class TestGenerationResponse(BaseModel):
    # ... existing fields ...
    mcp_server_used: str  # New field showing which server was used
```

### 6. **Dependency Management**

#### **Removed Dependencies:**
- `langchain`
- `transformers`
- `torch`
- `AutoTokenizer`
- `AutoModelForCausalLM`
- `HuggingFacePipeline`

#### **Added Dependencies:**
- `aiohttp` - For HTTP client operations
- `python-dotenv` - For environment variable management

#### **Minimal Requirements:**
```
# Core API framework
fastapi
uvicorn[standard]

# MCP integration essentials
aiohttp
python-dotenv

# Git integration
gitpython

# HTTP requests
requests

# Basic utilities
pydantic
```

### 7. **Environment Configuration**

Created `backend/env.template`:

```env
# MCP Configuration
CURSOR_API_KEY=your_cursor_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
MCP_CONFIG_FILE=backend/config/mcp_config.json

# Backend Configuration
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000

# Database Configuration (if needed)
DATABASE_URL=postgresql://user:password@localhost:5432/automation_testing

# Other Services
QDRANT_URL=http://localhost:6333
REDIS_URL=redis://localhost:6379
```

## Architecture Overview

### **Before (Local LLM)**
```
Frontend → Backend API → TestGenerator → LangChain → Local Model (distilgpt2)
```

### **After (Cursor MCP)**
```
Frontend → Backend API → TestGenerator → MCPService → Cursor MCP Server → AI Models
```

## Key Benefits

### 1. **Performance Improvements**
- **Faster Startup**: No need to load heavy ML models
- **Better Memory Usage**: Reduced memory footprint
- **Scalability**: Can handle multiple concurrent requests

### 2. **Reliability**
- **Fallback Support**: Automatic failover to backup servers
- **Error Recovery**: Better error handling and recovery mechanisms
- **Connection Management**: Proper connection lifecycle management

### 3. **Flexibility**
- **Multiple AI Providers**: Easy to switch between different MCP servers
- **Configuration Driven**: Server selection through configuration
- **Extensible**: Easy to add new MCP servers

### 4. **Security**
- **API Key Management**: Secure environment variable handling
- **No Local Models**: No need to store large model files locally
- **Network Isolation**: MCP servers can run in isolated environments

## Implementation Details

### **MCP Client Architecture**

The MCP client implements a robust communication layer:

1. **Transport Layer**: Supports both stdio and SSE transports
2. **Protocol Handling**: Implements MCP protocol specifications
3. **Tool Discovery**: Automatically discovers available tools
4. **Error Handling**: Comprehensive error handling and retry logic

### **Test Generation Flow**

1. **Request Processing**: API receives test generation request
2. **MCP Initialization**: Ensures MCP service is properly initialized
3. **Tool Selection**: Chooses appropriate MCP tool for test generation
4. **Prompt Construction**: Builds context-aware prompts
5. **MCP Call**: Sends request to MCP server
6. **Response Processing**: Parses and formats MCP response
7. **Cleanup**: Properly closes MCP connections

### **Configuration Management**

The configuration system provides:

1. **Server Definitions**: Multiple MCP server configurations
2. **Environment Variables**: Secure API key management
3. **Fallback Logic**: Automatic server failover
4. **Runtime Selection**: Dynamic server selection

## Testing and Validation

### **Test Files Created:**
- `backend/tests/test_mcp_integration.py` - Comprehensive MCP testing
- `backend/tests/test_mcp_minimal.py` - Minimal integration testing

### **Test Coverage:**
- **API Key Configuration**: Validates proper API key setup
- **MCP Client Initialization**: Tests client setup and configuration
- **Service Integration**: Tests end-to-end MCP service integration
- **Error Handling**: Tests error scenarios and recovery

## Security Considerations

### **API Key Security:**
- **Environment Variables**: API keys stored in environment variables
- **Git Ignore**: `.env` files excluded from version control
- **Template Files**: `env.template` provides secure configuration template
- **Validation Scripts**: Security verification scripts ensure no exposed keys

### **Network Security:**
- **Local Communication**: MCP servers run locally by default
- **Configurable Hosts**: Can be configured for remote servers
- **Transport Security**: Supports secure transport mechanisms

## Migration Guide

### **From Local LLM to MCP:**

1. **Install Dependencies**: Install new MCP dependencies
2. **Configure Environment**: Set up API keys and configuration
3. **Update Code**: Replace LangChain calls with MCP calls
4. **Test Integration**: Run integration tests
5. **Deploy**: Deploy with new configuration

### **Backward Compatibility:**
- **API Compatibility**: All existing API endpoints remain compatible
- **Response Format**: Response format unchanged
- **Configuration**: Old configuration files can be migrated

## Troubleshooting

### **Common Issues:**

1. **MCP Server Connection**: Check API keys and server configuration
2. **Tool Discovery**: Verify MCP server is running and accessible
3. **Environment Variables**: Ensure all required environment variables are set
4. **Network Issues**: Check network connectivity and firewall settings

### **Debugging:**
- **Logging**: Comprehensive logging for debugging
- **Error Messages**: Detailed error messages for troubleshooting
- **Health Checks**: Built-in health check endpoints
- **Status Monitoring**: Real-time status monitoring

## Future Enhancements

### **Planned Features:**
1. **Multiple AI Providers**: Support for additional MCP servers
2. **Caching Layer**: Implement response caching for better performance
3. **Load Balancing**: Distribute requests across multiple MCP servers
4. **Metrics Collection**: Add performance metrics and monitoring
5. **Configuration UI**: Web-based configuration management

### **Extensibility:**
- **Plugin System**: Easy addition of new MCP servers
- **Custom Tools**: Support for custom MCP tools
- **Middleware**: Pluggable middleware for request/response processing

## Conclusion

The Cursor MCP integration represents a significant improvement over the previous local LLM setup. It provides better performance, reliability, and scalability while maintaining API compatibility. The modular architecture makes it easy to extend and maintain, while the comprehensive configuration system provides flexibility for different deployment scenarios.

The integration successfully replaces the heavy local ML dependencies with a lightweight, efficient MCP client that can communicate with powerful AI models through the Cursor MCP server, resulting in a more robust and maintainable automation testing platform.

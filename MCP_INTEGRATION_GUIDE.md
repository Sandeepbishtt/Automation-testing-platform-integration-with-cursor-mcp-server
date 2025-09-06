# Cursor MCP Server Integration Guide

This guide explains how to integrate and use Cursor's Model Context Protocol (MCP) server with the automation testing platform.

## Overview

The platform now uses Cursor's MCP server instead of local LLMs for test generation. This provides several benefits:

- **Better Performance**: No need to run heavy models locally
- **Always Up-to-date**: Access to the latest AI models
- **Scalability**: Can handle multiple concurrent requests
- **Cost-effective**: Pay only for what you use

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend      │    │   MCP Server    │
│   (Angular)     │◄──►│   (FastAPI)    │◄──►│   (Cursor)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   MCP Client    │
                       │   Service       │
                       └─────────────────┘
```

## Setup Instructions

### 1. Get Cursor API Key

1. Sign up for Cursor at [cursor.com](https://cursor.com)
2. Go to your account settings
3. Generate an API key
4. Copy the key for configuration

### 2. Configure Environment

Create a `.env` file in the backend directory:

```env
# MCP Server Configuration
CURSOR_API_KEY=your_cursor_api_key_here
OPENAI_API_KEY=your_openai_api_key_here  # Optional fallback

# MCP Configuration File Path
MCP_CONFIG_FILE=config/mcp_config.json
```

### 3. MCP Server Configuration

The platform supports multiple MCP servers. Edit `backend/config/mcp_config.json`:

```json
{
  "servers": {
    "cursor-mcp": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-cursor"],
      "env": {
        "CURSOR_API_KEY": "${CURSOR_API_KEY}"
      },
      "transport": "stdio"
    },
    "openai-mcp": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-openai"],
      "env": {
        "OPENAI_API_KEY": "${OPENAI_API_KEY}"
      },
      "transport": "stdio"
    }
  },
  "default_server": "cursor-mcp",
  "test_generation": {
    "preferred_tools": [
      "generate_test_code",
      "create_test_suite",
      "analyze_code_changes"
    ],
    "fallback_server": "openai-mcp"
  }
}
```

### 4. Install Dependencies

```bash
# Install Python dependencies (no more PyTorch/transformers)
pip install -r backend/requirements.txt

# Install MCP server packages
npm install -g @modelcontextprotocol/server-cursor
npm install -g @modelcontextprotocol/server-openai
```

## Usage

### 1. Basic Test Generation

```python
from app.services.test_generator import TestGenerator, TestGenerationRequest

# Initialize generator
generator = TestGenerator()

# Create request
request = TestGenerationRequest(
    code_changes=[...],
    testable_elements=[...],
    test_type="ui",
    framework="playwright",
    language="javascript",
    rag_context="Jira ticket context",
    jira_issue_key="TEST-123"
)

# Generate tests
tests = await generator.generate_tests(request)

# Cleanup
await generator.shutdown()
```

### 2. API Endpoints

#### Generate Tests
```bash
POST /api/generate/tests
Content-Type: application/json

{
  "code_changes": [...],
  "testable_elements": [...],
  "test_type": "ui",
  "framework": "playwright",
  "language": "javascript",
  "mcp_server": "cursor-mcp",  # Optional: specify server
  "rag_context": "Jira ticket context",
  "jira_issue_key": "TEST-123"
}
```

#### Response
```json
{
  "generated_tests": [...],
  "test_suite": "...",
  "summary": {
    "total_tests": 3,
    "test_types": ["ui"],
    "total_duration": 90,
    "framework": "playwright",
    "language": "javascript",
    "mcp_server_used": "cursor-mcp"
  },
  "generation_id": "uuid"
}
```

## MCP Client Service

The `MCPService` class manages connections to MCP servers:

```python
from app.services.mcp_client import MCPService

# Initialize service
service = MCPService("path/to/mcp_config.json")

# Initialize connections
await service.initialize()

# Generate test code
test_code = await service.generate_test_code(
    prompt="Generate a Playwright test for login",
    context={"test_type": "ui", "framework": "playwright"}
)

# Shutdown
await service.shutdown()
```

## Available MCP Servers

### 1. Cursor MCP Server
- **Package**: `@modelcontextprotocol/server-cursor`
- **Purpose**: Primary test generation
- **Tools**: Test generation, code analysis
- **Requirements**: Cursor API key

### 2. OpenAI MCP Server
- **Package**: `@modelcontextprotocol/server-openai`
- **Purpose**: Fallback test generation
- **Tools**: GPT-4, GPT-3.5 integration
- **Requirements**: OpenAI API key

### 3. Filesystem MCP Server
- **Package**: `@modelcontextprotocol/server-filesystem`
- **Purpose**: File operations
- **Tools**: Read/write files, directory listing
- **Requirements**: None

## Testing

Run the MCP integration tests:

```bash
cd backend
python tests/test_mcp_integration.py
```

This will test:
- MCP client connection
- MCP service functionality
- Test generator integration
- Tool discovery and execution

## Troubleshooting

### Common Issues

1. **Connection Failed**
   ```
   Error: Failed to connect to MCP server
   ```
   - Check API keys in `.env` file
   - Verify MCP server packages are installed
   - Check network connectivity

2. **Tool Not Found**
   ```
   Error: No tools available for test generation
   ```
   - Verify MCP server is running
   - Check tool discovery in logs
   - Try different MCP server

3. **Empty Test Generation**
   ```
   Warning: Test code generation returned empty result
   ```
   - Check prompt format
   - Verify context is provided
   - Try with simpler prompts

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Manual Testing

Test MCP server directly:

```bash
# Test Cursor MCP server
npx @modelcontextprotocol/server-cursor

# Test OpenAI MCP server
npx @modelcontextprotocol/server-openai
```

## Performance Considerations

### Optimization Tips

1. **Connection Pooling**: Reuse MCP connections when possible
2. **Batch Requests**: Group multiple test generations
3. **Caching**: Cache generated tests for similar requests
4. **Fallback**: Use multiple MCP servers for reliability

### Monitoring

Monitor MCP server usage:

```python
# Check available tools
tools = client.get_available_tools()
print(f"Available tools: {[tool.name for tool in tools]}")

# Check connection status
print(f"Connected: {client.is_connected}")
```

## Security

### Best Practices

1. **API Keys**: Store in environment variables, never in code
2. **Network**: Use HTTPS for production deployments
3. **Access Control**: Limit MCP server access
4. **Audit**: Log all MCP interactions

### Environment Variables

```env
# Production
CURSOR_API_KEY=prod_key_here
OPENAI_API_KEY=prod_key_here

# Development
CURSOR_API_KEY=dev_key_here
OPENAI_API_KEY=dev_key_here
```

## Migration from Local LLM

If migrating from the previous local LLM setup:

1. **Remove Dependencies**: Uninstall PyTorch, transformers, LangChain
2. **Update Code**: Replace LLM calls with MCP service calls
3. **Configure MCP**: Set up MCP servers and API keys
4. **Test**: Run integration tests to verify functionality

## Support

For issues with MCP integration:

1. Check the [MCP documentation](https://modelcontextprotocol.io/)
2. Review Cursor's MCP server documentation
3. Check the platform's test logs
4. Open an issue in the project repository

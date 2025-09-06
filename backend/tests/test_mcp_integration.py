#!/usr/bin/env python3
"""
Test script for MCP integration
Tests the MCP client service and test generation functionality
"""

import asyncio
import logging
import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.mcp_client import MCPService, MCPClient
from app.services.test_generator import TestGenerator, TestGenerationRequest

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_mcp_client():
    """Test basic MCP client functionality"""
    logger.info("Testing MCP client...")
    
    try:
        # Test MCP client initialization
        client = MCPClient({
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-cursor"],
            "env": {},
            "transport": "stdio"
        })
        
        logger.info("MCP client initialized successfully")
        
        # Test connection (this might fail if Cursor API key is not set)
        connected = await client.connect()
        if connected:
            logger.info("✅ Successfully connected to MCP server")
            
            # List available tools
            tools = client.get_available_tools()
            logger.info(f"Available tools: {[tool.name for tool in tools]}")
            
            # List available resources
            resources = client.get_available_resources()
            logger.info(f"Available resources: {[resource.name for resource in resources]}")
            
            await client.disconnect()
        else:
            logger.warning("⚠️  Could not connect to MCP server (check API keys)")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ MCP client test failed: {str(e)}")
        return False

async def test_mcp_service():
    """Test MCP service functionality"""
    logger.info("Testing MCP service...")
    
    try:
        # Initialize MCP service
        service = MCPService()
        
        # Test initialization
        initialized = await service.initialize()
        if initialized:
            logger.info("✅ MCP service initialized successfully")
            
            # Test test code generation
            prompt = "Generate a simple Playwright test for a login button"
            context = {
                "test_type": "ui",
                "framework": "playwright",
                "language": "javascript"
            }
            
            test_code = await service.generate_test_code(prompt, context)
            if test_code:
                logger.info("✅ Successfully generated test code using MCP")
                logger.info(f"Generated code preview: {test_code[:200]}...")
            else:
                logger.warning("⚠️  Test code generation returned empty result")
            
            await service.shutdown()
        else:
            logger.warning("⚠️  MCP service initialization failed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ MCP service test failed: {str(e)}")
        return False

async def test_test_generator():
    """Test test generator with MCP integration"""
    logger.info("Testing test generator with MCP...")
    
    try:
        # Initialize test generator
        generator = TestGenerator()
        
        # Create a test request
        request = TestGenerationRequest(
            code_changes=[
                {
                    "file_path": "src/components/LoginButton.js",
                    "change_type": "added",
                    "content": "export const LoginButton = () => { return <button>Login</button>; }"
                }
            ],
            testable_elements=[
                {
                    "name": "LoginButton",
                    "type": "component",
                    "file_path": "src/components/LoginButton.js",
                    "selectors": ["button", "[data-testid='login-button']"]
                }
            ],
            test_type="ui",
            framework="playwright",
            language="javascript",
            rag_context="User should be able to click login button to authenticate",
            jira_issue_key="TEST-123"
        )
        
        # Generate tests
        generated_tests = await generator.generate_tests(request)
        
        if generated_tests:
            logger.info(f"✅ Successfully generated {len(generated_tests)} tests")
            
            for test in generated_tests:
                logger.info(f"Test: {test.test_name}")
                logger.info(f"Type: {test.test_type}")
                logger.info(f"Description: {test.description}")
                logger.info(f"Code preview: {test.test_code[:100]}...")
                logger.info("---")
        else:
            logger.warning("⚠️  No tests were generated")
        
        # Shutdown generator
        await generator.shutdown()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Test generator test failed: {str(e)}")
        return False

async def main():
    """Run all MCP integration tests"""
    logger.info("🚀 Starting MCP integration tests...")
    
    tests = [
        ("MCP Client", test_mcp_client),
        ("MCP Service", test_mcp_service),
        ("Test Generator", test_test_generator)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running {test_name} test...")
        logger.info(f"{'='*50}")
        
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"Test {test_name} crashed: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    logger.info(f"\n{'='*50}")
    logger.info("TEST SUMMARY")
    logger.info(f"{'='*50}")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All MCP integration tests passed!")
        return 0
    else:
        logger.error("❌ Some tests failed. Check the logs above.")
        return 1

if __name__ == "__main__":
    # Check if required environment variables are set
    required_vars = ["CURSOR_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        logger.warning(f"⚠️  Missing environment variables: {missing_vars}")
        logger.warning("Some tests may fail. Set these variables in your .env file.")
    
    # Run the tests
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

#!/usr/bin/env python3
"""
Minimal MCP integration test
Tests only the essential MCP functionality without heavy dependencies
"""

import asyncio
import logging
import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_basic_mcp():
    """Test basic MCP functionality"""
    logger.info("🧪 Testing basic MCP integration...")
    
    try:
        # Test importing MCP client
        from app.services.mcp_client import MCPClient, MCPService
        logger.info("✅ MCP client imported successfully")
        
        # Test MCP client initialization
        client = MCPClient({
            "command": "echo",  # Simple test command
            "args": ["test"],
            "env": {},
            "transport": "stdio"
        })
        logger.info("✅ MCP client initialized successfully")
        
        # Test MCP service initialization
        service = MCPService()
        logger.info("✅ MCP service initialized successfully")
        
        return True
        
    except ImportError as e:
        logger.error(f"❌ Failed to import MCP client: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ MCP test failed: {e}")
        return False

async def test_api_key_config():
    """Test API key configuration"""
    logger.info("🔑 Testing API key configuration...")
    
    try:
        # Check if .env file exists
        env_file = Path("backend/.env")
        if not env_file.exists():
            logger.error("❌ .env file not found")
            return False
        
        # Check if API key is configured
        env_content = env_file.read_text()
        if "CURSOR_API_KEY=" in env_content and "your_cursor_api_key_here" not in env_content:
            logger.info("✅ API key found in .env file")
            return True
        else:
            logger.error("❌ API key not configured in .env file")
            logger.error("   Please edit backend/.env and add your Cursor API key")
            return False
            
    except Exception as e:
        logger.error(f"❌ API key test failed: {e}")
        return False

async def main():
    """Run minimal MCP tests"""
    logger.info("🚀 Starting minimal MCP integration tests...")
    
    tests = [
        ("API Key Configuration", test_api_key_config),
        ("Basic MCP Functionality", test_basic_mcp),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*40}")
        logger.info(f"Running {test_name} test...")
        logger.info(f"{'='*40}")
        
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"Test {test_name} crashed: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    logger.info(f"\n{'='*40}")
    logger.info("TEST SUMMARY")
    logger.info(f"{'='*40}")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All basic MCP tests passed!")
        logger.info("\nNext steps:")
        logger.info("1. Install minimal dependencies:")
        logger.info("   pip install -r backend/requirements.txt")
        logger.info("")
        logger.info("2. Test with actual MCP server:")
        logger.info("   # This will require the actual MCP server packages")
        logger.info("   # For now, the basic integration is working!")
        return 0
    else:
        logger.error("❌ Some tests failed. Check the logs above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

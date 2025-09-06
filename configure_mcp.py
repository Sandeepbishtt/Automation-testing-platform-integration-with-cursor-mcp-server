#!/usr/bin/env python3
"""
Quick configuration script for Cursor MCP Integration
This script helps configure the API key and test the connection
"""

import os
import sys
from pathlib import Path

def configure_api_key():
    """Configure the Cursor API key in the .env file"""
    
    backend_dir = Path(__file__).parent / "backend"
    env_file = backend_dir / ".env"
    env_template = backend_dir / "env.template"
    
    print("🔑 Configuring Cursor API key...")
    print("⚠️  SECURITY WARNING: Never commit API keys to version control!")
    print("")
    
    # Create .env file if it doesn't exist
    if not env_file.exists():
        if env_template.exists():
            print("📝 Creating .env file from template...")
            env_file.write_text(env_template.read_text())
        else:
            print("❌ env.template not found!")
            return False
    
    # Check if API key is already configured
    env_content = env_file.read_text()
    if "CURSOR_API_KEY=your_cursor_api_key_here" in env_content:
        print("⚠️  Please edit backend/.env and replace:")
        print("   CURSOR_API_KEY=your_cursor_api_key_here")
        print("   with:")
        print("   CURSOR_API_KEY=your_actual_api_key_here")
        print("")
        print("🔒 The .env file is already in .gitignore for security")
        return False
    elif "CURSOR_API_KEY=" in env_content and "your_cursor_api_key_here" not in env_content:
        print("✅ API key appears to be configured!")
        return True
    else:
        print("⚠️  Could not determine API key status")
        return False

def test_configuration():
    """Test the MCP configuration"""
    
    print("\n🧪 Testing MCP configuration...")
    
    # Add backend to Python path
    backend_dir = Path(__file__).parent / "backend"
    sys.path.insert(0, str(backend_dir))
    
    try:
        # Test importing MCP client
        from app.services.mcp_client import MCPService
        print("✅ MCP client imported successfully")
        
        # Test MCP service initialization
        service = MCPService()
        print("✅ MCP service initialized successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Failed to import MCP client: {e}")
        print("💡 Make sure to install dependencies: pip install -r backend/requirements.txt")
        return False
    except Exception as e:
        print(f"❌ MCP service test failed: {e}")
        return False

def main():
    """Main configuration function"""
    
    print("🚀 Cursor MCP Integration Configuration")
    print("=" * 50)
    
    # Configure API key
    if not configure_api_key():
        print("❌ Failed to configure API key")
        return 1
    
    # Test configuration
    if not test_configuration():
        print("❌ Configuration test failed")
        return 1
    
    print("\n🎉 Configuration complete!")
    print("\nNext steps:")
    print("1. Install dependencies:")
    print("   pip install -r backend/requirements.txt")
    print("   npm install -g @modelcontextprotocol/server-cursor")
    print("")
    print("2. Test the integration:")
    print("   cd backend && python tests/test_mcp_integration.py")
    print("")
    print("3. Start the platform:")
    print("   cd infra && docker-compose up -d && cd ..")
    print("   cd backend && python -m uvicorn app.main:app --reload")
    print("")
    print("Your Cursor MCP integration is ready! 🔑")
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

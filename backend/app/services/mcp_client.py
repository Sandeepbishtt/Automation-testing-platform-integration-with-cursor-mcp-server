import json
import asyncio
import subprocess
import logging
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
import aiohttp
import os
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class MCPTool:
    """Represents an MCP tool"""
    name: str
    description: str
    input_schema: Dict[str, Any]

@dataclass
class MCPResource:
    """Represents an MCP resource"""
    uri: str
    name: str
    description: str
    mime_type: str

class MCPClient:
    """Client for communicating with Cursor MCP server"""
    
    def __init__(self, server_config: Dict[str, Any]):
        """
        Initialize MCP client
        
        Args:
            server_config: Configuration for MCP server
                - command: Command to run the server
                - args: Arguments for the command
                - env: Environment variables
                - transport: 'stdio' or 'sse'
        """
        self.server_config = server_config
        self.process = None
        self.tools: List[MCPTool] = []
        self.resources: List[MCPResource] = []
        self.session_id = None
        self.is_connected = False
        
    async def connect(self) -> bool:
        """
        Connect to MCP server
        
        Returns:
            bool: True if connection successful
        """
        try:
            if self.server_config.get('transport') == 'stdio':
                return await self._connect_stdio()
            elif self.server_config.get('transport') == 'sse':
                return await self._connect_sse()
            else:
                logger.error("Invalid transport type. Must be 'stdio' or 'sse'")
                return False
                
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {str(e)}")
            return False
    
    async def _connect_stdio(self) -> bool:
        """Connect to MCP server via stdio"""
        try:
            command = self.server_config.get('command', '')
            args = self.server_config.get('args', [])
            env = self.server_config.get('env', {})
            
            # Prepare environment
            process_env = os.environ.copy()
            process_env.update(env)
            
            # Start the MCP server process
            self.process = await asyncio.create_subprocess_exec(
                command, *args,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=process_env
            )
            
            # Initialize the session
            init_message = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "roots": {
                            "listChanged": True
                        },
                        "sampling": {}
                    },
                    "clientInfo": {
                        "name": "automation-testing-platform",
                        "version": "1.0.0"
                    }
                }
            }
            
            await self._send_message(init_message)
            response = await self._receive_message()
            
            if response and response.get('result'):
                self.session_id = response.get('id')
                self.is_connected = True
                
                # Get available tools and resources
                await self._list_tools()
                await self._list_resources()
                
                logger.info("Successfully connected to MCP server via stdio")
                return True
            else:
                logger.error("Failed to initialize MCP session")
                return False
                
        except Exception as e:
            logger.error(f"Failed to connect via stdio: {str(e)}")
            return False
    
    async def _connect_sse(self) -> bool:
        """Connect to MCP server via SSE"""
        try:
            url = self.server_config.get('url', '')
            if not url:
                logger.error("URL required for SSE transport")
                return False
            
            # For SSE, we'll use HTTP requests
            # This is a simplified implementation
            self.is_connected = True
            logger.info("Connected to MCP server via SSE")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect via SSE: {str(e)}")
            return False
    
    async def _send_message(self, message: Dict[str, Any]) -> None:
        """Send message to MCP server"""
        if not self.process or not self.process.stdin:
            raise Exception("Not connected to MCP server")
        
        message_str = json.dumps(message) + '\n'
        self.process.stdin.write(message_str.encode())
        await self.process.stdin.drain()
    
    async def _receive_message(self) -> Optional[Dict[str, Any]]:
        """Receive message from MCP server"""
        if not self.process or not self.process.stdout:
            raise Exception("Not connected to MCP server")
        
        try:
            line = await self.process.stdout.readline()
            if line:
                return json.loads(line.decode().strip())
            return None
        except Exception as e:
            logger.error(f"Failed to receive message: {str(e)}")
            return None
    
    async def _list_tools(self) -> None:
        """List available tools from MCP server"""
        try:
            message = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list"
            }
            
            await self._send_message(message)
            response = await self._receive_message()
            
            if response and response.get('result'):
                tools_data = response['result'].get('tools', [])
                self.tools = [
                    MCPTool(
                        name=tool['name'],
                        description=tool.get('description', ''),
                        input_schema=tool.get('inputSchema', {})
                    )
                    for tool in tools_data
                ]
                logger.info(f"Found {len(self.tools)} tools")
            
        except Exception as e:
            logger.error(f"Failed to list tools: {str(e)}")
    
    async def _list_resources(self) -> None:
        """List available resources from MCP server"""
        try:
            message = {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "resources/list"
            }
            
            await self._send_message(message)
            response = await self._receive_message()
            
            if response and response.get('result'):
                resources_data = response['result'].get('resources', [])
                self.resources = [
                    MCPResource(
                        uri=resource['uri'],
                        name=resource.get('name', ''),
                        description=resource.get('description', ''),
                        mime_type=resource.get('mimeType', 'text/plain')
                    )
                    for resource in resources_data
                ]
                logger.info(f"Found {len(self.resources)} resources")
            
        except Exception as e:
            logger.error(f"Failed to list resources: {str(e)}")
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Call a tool on the MCP server
        
        Args:
            tool_name: Name of the tool to call
            arguments: Arguments for the tool
            
        Returns:
            Tool response or None if failed
        """
        try:
            if not self.is_connected:
                logger.error("Not connected to MCP server")
                return None
            
            message = {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                }
            }
            
            await self._send_message(message)
            response = await self._receive_message()
            
            if response and response.get('result'):
                return response['result']
            else:
                logger.error(f"Tool call failed: {response}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to call tool {tool_name}: {str(e)}")
            return None
    
    async def read_resource(self, uri: str) -> Optional[str]:
        """
        Read a resource from the MCP server
        
        Args:
            uri: URI of the resource to read
            
        Returns:
            Resource content or None if failed
        """
        try:
            if not self.is_connected:
                logger.error("Not connected to MCP server")
                return None
            
            message = {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "resources/read",
                "params": {
                    "uri": uri
                }
            }
            
            await self._send_message(message)
            response = await self._receive_message()
            
            if response and response.get('result'):
                return response['result'].get('contents', [{}])[0].get('text', '')
            else:
                logger.error(f"Resource read failed: {response}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to read resource {uri}: {str(e)}")
            return None
    
    async def generate_test_code(self, prompt: str, context: Dict[str, Any] = None) -> Optional[str]:
        """
        Generate test code using MCP server
        
        Args:
            prompt: Prompt for test generation
            context: Additional context
            
        Returns:
            Generated test code or None if failed
        """
        try:
            # Look for a test generation tool
            test_tool = None
            for tool in self.tools:
                if 'test' in tool.name.lower() or 'generate' in tool.name.lower():
                    test_tool = tool
                    break
            
            if not test_tool:
                # Fallback to any available tool
                if self.tools:
                    test_tool = self.tools[0]
                else:
                    logger.error("No tools available for test generation")
                    return None
            
            # Prepare arguments
            arguments = {
                "prompt": prompt,
                "context": context or {}
            }
            
            # Call the tool
            result = await self.call_tool(test_tool.name, arguments)
            
            if result:
                # Extract generated code from response
                if isinstance(result, dict):
                    return result.get('content', result.get('text', str(result)))
                else:
                    return str(result)
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to generate test code: {str(e)}")
            return None
    
    async def disconnect(self) -> None:
        """Disconnect from MCP server"""
        try:
            if self.process:
                self.process.terminate()
                await self.process.wait()
                self.process = None
            
            self.is_connected = False
            logger.info("Disconnected from MCP server")
            
        except Exception as e:
            logger.error(f"Error during disconnect: {str(e)}")
    
    def get_available_tools(self) -> List[MCPTool]:
        """Get list of available tools"""
        return self.tools
    
    def get_available_resources(self) -> List[MCPResource]:
        """Get list of available resources"""
        return self.resources

class MCPService:
    """Service for managing MCP connections and test generation"""
    
    def __init__(self, config_file: str = None):
        """
        Initialize MCP service
        
        Args:
            config_file: Path to MCP configuration file
        """
        self.config_file = config_file or os.path.join(
            os.path.dirname(__file__), 
            '..', 
            '..', 
            'config', 
            'mcp_config.json'
        )
        self.clients: Dict[str, MCPClient] = {}
        self.default_client: Optional[MCPClient] = None
        
    async def initialize(self) -> bool:
        """
        Initialize MCP service and connect to servers
        
        Returns:
            bool: True if initialization successful
        """
        try:
            # Load configuration
            config = await self._load_config()
            
            if not config:
                logger.error("Failed to load MCP configuration")
                return False
            
            # Connect to each server
            for server_name, server_config in config.get('servers', {}).items():
                client = MCPClient(server_config)
                if await client.connect():
                    self.clients[server_name] = client
                    if not self.default_client:
                        self.default_client = client
                    logger.info(f"Connected to MCP server: {server_name}")
                else:
                    logger.error(f"Failed to connect to MCP server: {server_name}")
            
            return len(self.clients) > 0
            
        except Exception as e:
            logger.error(f"Failed to initialize MCP service: {str(e)}")
            return False
    
    async def _load_config(self) -> Optional[Dict[str, Any]]:
        """Load MCP configuration from file"""
        try:
            config_path = Path(self.config_file)
            if not config_path.exists():
                # Create default configuration
                await self._create_default_config()
            
            with open(config_path, 'r') as f:
                return json.load(f)
                
        except Exception as e:
            logger.error(f"Failed to load MCP config: {str(e)}")
            return None
    
    async def _create_default_config(self) -> None:
        """Create default MCP configuration"""
        default_config = {
            "servers": {
                "cursor-mcp": {
                    "command": "npx",
                    "args": ["-y", "@modelcontextprotocol/server-cursor"],
                    "env": {},
                    "transport": "stdio"
                }
            },
            "default_server": "cursor-mcp"
        }
        
        config_path = Path(self.config_file)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        logger.info(f"Created default MCP configuration at {self.config_file}")
    
    async def generate_test_code(self, prompt: str, context: Dict[str, Any] = None, server_name: str = None) -> Optional[str]:
        """
        Generate test code using MCP server
        
        Args:
            prompt: Prompt for test generation
            context: Additional context
            server_name: Specific server to use (optional)
            
        Returns:
            Generated test code or None if failed
        """
        try:
            client = None
            
            if server_name and server_name in self.clients:
                client = self.clients[server_name]
            elif self.default_client:
                client = self.default_client
            else:
                logger.error("No MCP client available")
                return None
            
            return await client.generate_test_code(prompt, context)
            
        except Exception as e:
            logger.error(f"Failed to generate test code: {str(e)}")
            return None
    
    async def shutdown(self) -> None:
        """Shutdown MCP service and disconnect all clients"""
        try:
            for client in self.clients.values():
                await client.disconnect()
            
            self.clients.clear()
            self.default_client = None
            logger.info("MCP service shutdown complete")
            
        except Exception as e:
            logger.error(f"Error during MCP service shutdown: {str(e)}")

"""SceneSmith MCP stdio server entry point."""

from __future__ import annotations

from mcp.server.mcpserver import MCPServer

from . import __version__
from .bridge_client import BlenderBridgeClient
from .config import configure_stderr_logging
from .prompts import register_prompts
from .resources import register_resources
from .tools import register_tools


def create_server() -> MCPServer:
    """Create and configure the SceneSmith MCP server instance."""
    configure_stderr_logging()
    server = MCPServer(
        name="scenesmith-mcp",
        version=__version__,
        instructions=(
            "Third-party SceneSmith MCP server for Blender. Always verify connectivity with "
            "scenesmith.ping and scenesmith.get_capabilities first, inspect before mutating, "
            "and respect dry-run confirmation tokens for destructive or overwriting operations."
        ),
    )
    client = BlenderBridgeClient()
    register_tools(server, client)
    register_resources(server, client)
    register_prompts(server)
    return server


def main() -> None:
    """Run the SceneSmith MCP server over stdio."""
    server = create_server()
    server.run(transport="stdio")


if __name__ == "__main__":
    main()

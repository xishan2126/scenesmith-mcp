"""Read-only MCP resources exposed by SceneSmith MCP."""

from __future__ import annotations

import json
from typing import Any

from mcp.server.mcpserver import MCPServer

from .bridge_client import BlenderBridgeClient, BridgeClientError


async def _read_bridge_json(client: BlenderBridgeClient, operation: str, args: dict[str, Any] | None = None) -> str:
    try:
        data = await client.call(operation, args or {})
        return json.dumps(data, indent=2)
    except BridgeClientError as exc:
        return json.dumps(exc.to_dict(), indent=2)


def register_resources(server: MCPServer, client: BlenderBridgeClient) -> None:
    """Register the 5 read-only SceneSmith MCP resources."""

    @server.resource("scenesmith://scene/summary", mime_type="application/json")
    async def scene_summary_resource() -> str:
        """Current active Blender scene summary."""
        return await _read_bridge_json(client, "get_scene_summary")

    @server.resource("scenesmith://scene/objects", mime_type="application/json")
    async def scene_objects_resource() -> str:
        """Paginated object index (first 100 objects) from the active scene."""
        return await _read_bridge_json(client, "list_objects", {"offset": 0, "limit": 100})

    @server.resource("scenesmith://scene/render-settings", mime_type="application/json")
    async def scene_render_settings_resource() -> str:
        """Current render engine, output, and color-management status."""
        return await _read_bridge_json(client, "get_render_status")

    @server.resource("scenesmith://project/dependencies", mime_type="application/json")
    async def project_dependencies_resource() -> str:
        """External images, libraries, and fonts referenced by the .blend file."""
        return await _read_bridge_json(client, "get_project_dependencies")

    @server.resource("scenesmith://capabilities", mime_type="application/json")
    async def capabilities_resource() -> str:
        """Supported operations, safety gates, and Blender build capabilities."""
        return await _read_bridge_json(client, "get_capabilities")

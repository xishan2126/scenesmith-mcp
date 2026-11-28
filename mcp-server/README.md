# SceneSmith MCP Server

Local `stdio` Model Context Protocol (MCP) server for the **SceneSmith MCP** Blender extension.

- Uses the official Python `mcp` SDK (`MCPServer`, `stdio` transport).
- Reserves `stdout` strictly for JSON-RPC messages and logs redacted diagnostics to `stderr`.
- Exposes 39 typed `scenesmith.*` tools, 5 read-only `scenesmith://*` resources, and 4 workflow prompts.

See the root [README.md](../README.md) and [ARCHITECTURE.md](../ARCHITECTURE.md) for installation, security guarantees, and the 94-skill Agent Skills library.

# Changelog

All notable changes to **SceneSmith MCP** are documented in this file.

## [0.1.0] - 2026-11-28

### Added
- **Blender Extension (`addon/scenesmith_mcp`):**
  - Modern `blender_manifest.toml` (`schema_version = "1.0.0"`, `SPDX:GPL-3.0-or-later`, `blender_version_min = "5.2.0"`).
  - Non-blocking loopback TCP bridge (`127.0.0.1`, ephemeral port) driven by `bpy.app.timers` on Blender's main thread.
  - Per-session bearer token authentication with constant-time comparison and bounded JSON framing.
  - Preferences panel and `SceneSmith` 3D View sidebar (`N`-panel) with Start/Stop Bridge, category safety gates, Copy MCP Config, Scene Summary, Scene Audit, and Diagnostics.
  - Allowlisted typed operation handlers across scene inspection, objects, modifiers, meshes, UVs, materials, nodes, cameras/lights, rendering, animation, and export.
  - Two-phase dry-run and state-bound confirmation token system for destructive/overwriting operations, plus path safety and undo boundaries.
- **MCP Stdio Server (`mcp-server/`):**
  - Built on the official Python `mcp` SDK (`stdio` transport, stderr logging with secret redaction).
  - 39 typed `scenesmith.*` tools, 5 read-only `scenesmith://*` resources, and 4 reusable MCP prompts.
- **94 Agent Skills (`.agents/skills/`):**
  - Complete 94-skill library covering Scene Intelligence, Modeling, UVs, Materials, Lighting/Cameras, Geometry Nodes, Animation/Rigging, Physics, Rendering/Compositing, and Export/Delivery.
- **Tooling & Tests:**
  - `scripts/validate_skills.py`, `scripts/validate_tool_catalog.py`, `scripts/build_extension.py`, `scripts/install_mcp_server.py`, `scripts/install_skills.py`.
  - Unit, bridge/MCP integration, security, and Blender 5.2.1 LTS `--background` integration test suites.
  - GitHub Actions CI workflow (`.github/workflows/ci.yml`).

### Known Limitations
- Tested on **Blender 5.2.1 LTS** (Windows). Blender 4.2 LTS / 4.5 LTS / 5.1 Blender Lab MCP interoperability are not yet directly executed in CI and remain documented targets.
- Interactive GUI-only workflows (sculpt strokes, weight painting, interactive modal tools) and heavy simulation bakes (fluid/cloth caches) are explicitly marked as preflight/manual rather than automated in v0.1.0.

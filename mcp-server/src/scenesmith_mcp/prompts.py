"""Reusable MCP workflow prompts that clarify missing user choices before acting."""

from __future__ import annotations

from mcp.server.mcpserver import MCPServer


def register_prompts(server: MCPServer) -> None:
    """Register reusable SceneSmith workflow prompts."""

    @server.prompt()
    def plan_product_render(product_name: str = "", target_resolution: str = "") -> str:
        """Plan a studio product render workflow using SceneSmith typed tools."""
        return (
            "You are assisting with a Blender product render via SceneSmith MCP.\n"
            f"Product target: {product_name or '<ask user which object/product to frame>'}\n"
            f"Requested resolution/aspect: {target_resolution or '<ask user for output resolution & format>'}\n\n"
            "Steps:\n"
            "1. Call `scenesmith.ping` and `scenesmith.get_scene_summary`.\n"
            "2. Inspect the product object(s) and existing lights/cameras.\n"
            "3. Ask the user for any missing framing angle, backdrop preference, or output path—do not invent them.\n"
            "4. Propose a studio lighting & camera plan before mutating, then run `scenesmith.validate_scene` "
            "(profile='RENDER_READY') before requesting render confirmation."
        )

    @server.prompt()
    def audit_asset_for_game_engine(target_engine: str = "", object_name: str = "") -> str:
        """Audit geometry, scale, UVs, and materials before exporting to a game engine."""
        return (
            "Audit a Blender asset for real-time game engine readiness via SceneSmith MCP.\n"
            f"Target engine: {target_engine or '<ask user: Unreal / Unity / Godot / generic glTF>'}\n"
            f"Target object: {object_name or '<ask user or inspect list_objects>'}\n\n"
            "Steps:\n"
            "1. Call `scenesmith.ping`, `scenesmith.inspect_object`, `scenesmith.audit_mesh`, and `scenesmith.audit_uvs`.\n"
            "2. Run `scenesmith.validate_scene(profile='GAME_EXPORT')`.\n"
            "3. Report non-unit scale, non-manifold geometry, missing UVs, UV overlaps, and missing textures.\n"
            "4. Ask the user for export format (GLB/FBX) and target output path before calling `scenesmith.export_asset`."
        )

    @server.prompt()
    def prepare_model_for_3d_print(object_name: str = "", target_units: str = "") -> str:
        """Inspect manifoldness, normals, and real-world dimensions prior to STL export."""
        return (
            "Prepare a Blender mesh for 3D printing via SceneSmith MCP.\n"
            f"Target object: {object_name or '<ask user which mesh to check>'}\n"
            f"Target physical size/units: {target_units or '<ask user for mm/cm target dimensions>'}\n\n"
            "Steps:\n"
            "1. Call `scenesmith.get_scene_summary`, `scenesmith.inspect_object`, and `scenesmith.audit_mesh`.\n"
            "2. Run `scenesmith.validate_scene(profile='PRINT_3D')`.\n"
            "3. If non-manifold edges or flipped normals exist, propose repairs (`recalculate_normals`, dry-run `merge_vertices`, or manual cleanup).\n"
            "4. Confirm desired physical scale and output `.stl` path with the user before exporting."
        )

    @server.prompt()
    def prepare_scene_for_handoff(destination_purpose: str = "") -> str:
        """Run scene cleanup, dependency, and checkpoint checks before handoff or archival."""
        return (
            "Prepare a Blender project for clean handoff or archival via SceneSmith MCP.\n"
            f"Handoff purpose: {destination_purpose or '<ask user: teammate .blend handoff / render farm / archive>'}\n\n"
            "Steps:\n"
            "1. Call `scenesmith.get_scene_summary`, `scenesmith.inspect_collections`, and `scenesmith.get_project_dependencies`.\n"
            "2. Run `scenesmith.validate_scene(profile='HANDOFF')`.\n"
            "3. Report missing external files, unorganized collections, or unapplied modifiers.\n"
            "4. Propose collection/naming cleanup with dry-run confirmation, then save a versioned checkpoint via `scenesmith.save_checkpoint`."
        )

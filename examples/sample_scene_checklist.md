# Sample Scene Preflight Checklist

Use this checklist before rendering or exporting a Blender asset with SceneSmith MCP:

1. **Verify Bridge Connection**
   - Run `scenesmith.ping` and `scenesmith.get_capabilities`.
2. **Inspect Scene Baseline**
   - Run `scenesmith.get_scene_summary` and `scenesmith.list_objects`.
   - Confirm units (`METRIC` / `scale_length=1.0`), active camera, and object scales (`[1, 1, 1]`).
3. **Check Topology & UVs**
   - Run `scenesmith.audit_mesh` on hero meshes (zero non-manifold edges, zero degenerate faces).
   - Run `scenesmith.audit_uvs` (UV layer exists, zero out-of-bounds loops for game assets).
4. **Check External Dependencies**
   - Run `scenesmith.get_project_dependencies` and verify zero missing images/libraries.
5. **Run Profile Validation**
   - Run `scenesmith.validate_scene` with `GAME_EXPORT`, `PRINT_3D`, `RENDER_READY`, or `HANDOFF`.
6. **Checkpoint & Export**
   - Save a versioned checkpoint via `scenesmith.save_checkpoint`.
   - Export with `scenesmith.export_asset` and verify output `size_bytes > 0`.

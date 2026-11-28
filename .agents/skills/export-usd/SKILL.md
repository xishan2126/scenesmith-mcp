---
name: export-usd
description: Validate hierarchy, collections, transforms, UVs, and materials, then export USD (`.usd`, `.usda`, `.usdc`) scenes or assets with post-export verification and compatibility caveats. Use for USD pipelines.
---

## When to use
Use this skill when exporting assets or assembled scenes to Universal Scene Description (`.usd`, `.usda`, `.usdc`) for Omniverse, Unreal Engine USD, Houdini, Solaris, or Apple/VisionOS workflows (note: for Apple `.usdz` RealityKit packaging, check platform tools after `.usdc` export).

## Required inputs
- Target USD output path (`.usd`, `.usda`, or `.usdc`), scope (`selected_only` / `object_names` vs full scene), and whether modifiers should be evaluated on export.

## Workflow
1. Verify connectivity and USD exporter availability (`exporters.usd: true`) via `scenesmith.ping` and `scenesmith.get_capabilities`.
2. Inspect collection hierarchy (`scenesmith.inspect_collections`), object transforms/scale (`scenesmith.list_objects`, `scenesmith.inspect_object`), and external textures (`scenesmith.get_project_dependencies`).
   - Flag non-unit object scales (`!= [1, 1, 1]`) and messy collection/object naming (`naming-and-organization`), because USD prim paths mirror Blender collection/object names!
   - Inspect materials via `scenesmith.inspect_node_tree`: standard `Principled BSDF` + image textures translate cleanly to `UsdPreviewSurface`, whereas complex Blender-only procedural nodes do not.
3. Run `scenesmith.validate_scene` (`profile: "GAME_EXPORT"` or `"HANDOFF"`).
4. Export via `scenesmith.export_asset` (`format: "USD"`, `filepath`, `selected_only`, `object_names`, `apply_modifiers: true`, `scale_factor: 1.0`). Present the dry-run summary and obtain `confirm_token` if overwriting an existing file.
5. Verify `exported: true`, `filepath`, and `size_bytes > 0` in the response, and list manual USD caveats (e.g., instancing/MaterialX/relative texture paths if moving the `.usd` file to another machine).

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and USD exporter support.
- `scenesmith.inspect_collections` / `scenesmith.list_objects` / `scenesmith.inspect_object` — verify clean prim hierarchy and transforms.
- `scenesmith.get_project_dependencies` / `scenesmith.inspect_node_tree` — check texture paths and `UsdPreviewSurface`-compatible shaders.
- `scenesmith.validate_scene` — preflight checks before export.
- `scenesmith.export_asset` (`format: "USD"`) — export USD file and verify disk output.

## Safety and rollback
- Never assume relative texture paths inside an exported `.usda`/`.usdc` remain portable unless textures live in a clean adjacent subfolder or are packed/copied with the delivery package.
- **Failure modes:** Spaces or special characters in Blender names sanitize awkwardly in USD prim paths; procedural-only shader networks export as fallback gray `UsdPreviewSurface`.

## Validation checklist
- [ ] Collection and object names form a clean, conflict-free prim hierarchy.
- [ ] External texture paths exist (`get_project_dependencies`) and materials use `Principled BSDF`.
- [ ] `scenesmith.export_asset` confirms USD file exists and `size_bytes > 0`.

## Example request
"Validate hierarchy and materials in my archviz scene and export it to `C:/Exports/lobby_scene.usdc`."

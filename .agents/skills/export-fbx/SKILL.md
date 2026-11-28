---
name: export-fbx
description: Prepare scale, orientation, smoothing, UVs, and modifiers, then export validated FBX assets for Unreal Engine, Unity, or DCC interchange. Use when exporting `.fbx` files.
---

## When to use
Use this skill when delivering `.fbx` assets to Unreal Engine, Unity, Maya, or 3ds Max. For web/Godot real-time delivery prefer `export-gltf`; for USD pipelines use `export-usd`.

## Required inputs
- Target `.fbx` output path and target engine/DCC (`Unreal Engine`, `Unity`, or `General DCC`) to verify axis/scale conventions.
- Object selection (`selected_only` / `object_names`) and whether modifiers should be applied on export.

## Workflow
1. Verify connectivity and FBX exporter availability (`exporters.fbx: true`) via `scenesmith.ping` and `scenesmith.get_capabilities`.
2. Inspect scene units (`scenesmith.get_scene_summary`: metric `1.0 m` expected) and target objects (`scenesmith.inspect_object`):
   - Confirm clean unit scale (`[1, 1, 1]`), outward normals (`scenesmith.audit_mesh` / `recalculate_normals`), and valid UV layers (`scenesmith.audit_uvs`).
   - Check material slots (`material-slot-cleanup`) so no stray empty slots export into engine import dialogs.
3. Run `scenesmith.validate_scene` (`profile: "GAME_EXPORT"`).
4. Execute `scenesmith.export_asset` (`format: "FBX"`, `filepath`, `selected_only`, `object_names`, `apply_modifiers`, `scale_factor: 1.0`). If overwriting an existing `.fbx`, inspect the dry-run summary and confirm with `confirm_token`.
5. Note engine-specific manual FBX options (`Smoothing: Face`, `Armature -> Add Leaf Bones: OFF`, `Tangent Space` if normal maps baked with MikkTSpace) for the user to verify in Blender's FBX dialog when skeletal/custom armature flags are needed.
6. Confirm the exported `.fbx` path and non-zero `size_bytes` from `export_asset`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and FBX exporter availability.
- `scenesmith.get_scene_summary` / `scenesmith.inspect_object` — check metric units, scale, and modifiers.
- `scenesmith.audit_mesh` / `scenesmith.audit_uvs` — verify normals, manifoldness, and UV layers.
- `scenesmith.validate_scene` (`GAME_EXPORT`) — preflight export readiness.
- `scenesmith.export_asset` — preview and write `.fbx` with file verification.

## Safety and rollback
- Save a `.blend` checkpoint (`scenesmith.save_checkpoint`) before applying destructive modifiers permanently; prefer `apply_modifiers: true` on export when non-destructive stacks should stay live in `.blend`.
- **Failure modes:** Non-1.0 object scale or `0.01` unit mismatches produce 100x giant or tiny meshes in Unreal/Unity; missing UVs break lightmap/tangent normal import.

## Validation checklist
- [ ] Metric units (`1.0 m`) and unit object scale (`[1, 1, 1]`) are verified.
- [ ] `scenesmith.validate_scene` (`GAME_EXPORT`) has no `fail` errors.
- [ ] `scenesmith.export_asset` confirms `.fbx` creation with `size_bytes > 0`.

## Example request
"Check `Modular_Wall_01` UVs and scale, then export it to `C:/Exports/Modular_Wall_01.fbx` for Unreal Engine."

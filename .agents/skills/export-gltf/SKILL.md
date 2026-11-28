---
name: export-gltf
description: Validate meshes, UVs, PBR materials, scale, and animation readiness, then export clean GLB or glTF assets with post-export file verification. Use for web, Godot, Three.js, and real-time 3D delivery.
---

## When to use
Use this skill when exporting static or animated 3D assets to `.glb` (single binary) or `.gltf` (separate JSON/bins/textures) for web viewers, Godot, Three.js, or real-time pipelines. For Unreal/Unity FBX pipelines use `export-fbx`; for 3D printing use `export-stl`.

## Required inputs
- Target output path ending in `.glb` or `.gltf`.
- Scope (`selected_only` vs full scene), object list (if selective), and whether animations or PBR materials should be included.

## Workflow
1. Verify connectivity and exporter availability (`exporters.gltf: true`) via `scenesmith.ping` and `scenesmith.get_capabilities`.
2. Inspect target objects via `scenesmith.list_objects` and `scenesmith.inspect_object`:
   - Confirm scale is `[1, 1, 1]` (or flag `Apply Scale` before export if non-unit) and check modifier stacks (ensure unapplied generators won't export unexpectedly unless `apply_modifiers` is intended).
   - Verify UV layers via `scenesmith.audit_uvs` and material node connectivity (`Principled BSDF -> Material Output`) via `scenesmith.inspect_node_tree`. Note that complex procedural Blender noise nodes do not export to glTF unless baked to PBR textures (`texture-bake-workflow`).
3. Run `scenesmith.validate_scene` (`profile: "GAME_EXPORT"`).
4. Run `scenesmith.export_asset` (`format: "GLB"` or `"GLTF"`, `filepath`, `selected_only`, `object_names`, `apply_modifiers: true/false`, `yup: true`, `scale_factor: 1.0`).
   - If the target file already exists or `object_names` > 1 batch, `export_asset` returns a dry-run preview + `confirm_token`; review and obtain user confirmation before committing.
5. Verify the returned `exported: true`, `filepath`, and `size_bytes > 0` in the tool response, and instruct the user on optional re-import check (`delivery-package-validation`).

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and glTF exporter availability.
- `scenesmith.list_objects` / `scenesmith.inspect_object` — verify scale, transforms, and modifiers.
- `scenesmith.audit_uvs` / `scenesmith.inspect_node_tree` — confirm UVs and glTF-compatible Principled shading.
- `scenesmith.validate_scene` (`GAME_EXPORT`) — preflight game/real-time export checks.
- `scenesmith.export_asset` — preview and export `.glb`/`.gltf` with output verification.

## Safety and rollback
- Never overwrite an existing `.glb`/`.gltf` without presenting the dry-run preview and obtaining `confirm_token`.
- **Failure modes:** Procedural-only shader nodes export as flat default materials in glTF; unapplied negative scale flips face winding; `+Y Up` mismatch tilts models sideways in web viewers.

## Validation checklist
- [ ] `scenesmith.validate_scene` (`GAME_EXPORT`) reports zero `fail` blockers.
- [ ] Materials use Principled BSDF with image textures (or flat PBR scalars), not unsupported procedural-only chains.
- [ ] `scenesmith.export_asset` response confirms file existence and `size_bytes > 0`.

## Example request
"Audit `SciFi_Crate` for game export and export it as `C:/Exports/scifi_crate.glb` with Y-up and modifiers applied."

---
name: modular-kit-builder
description: Build grid-snapped modular architectural or environment kit pieces with consistent pivot spacing, naming, collections, and export preflight.
---

## When to use
Use this skill when creating modular environment kits (walls, floor tiles, pillars, doorways, trim strips, catwalks) that must snap seamlessly on a metric grid in Unreal, Unity, or Godot without gaps or z-fighting.

## Required inputs
- Base grid increment (e.g., `0.5m`, `1.0m`, `2.0m`, `4.0m`) and wall height/thickness.
- List of kit modules (`Wall_4x3`, `Corner_Outer`, `Floor_2x2`, `Pillar_01`) and target collection/export format.

## Workflow
1. Verify connectivity with `scenesmith.ping` and confirm `METRIC` units (`scale_length: 1.0`) via `scenesmith.get_scene_summary`.
2. Inspect existing kit pieces with `scenesmith.list_objects` to match existing grid multiples and naming conventions (`SM_Kit_<Module>`).
3. Construct each module using `scenesmith.create_primitive` and `scenesmith.transform_object` so bounding `dimensions` are exact grid multiples (e.g., `4.0m x 0.2m x 3.0m` wall, `2.0m x 2.0m x 0.1m` floor).
   - **Pivot honesty:** `create_primitive` centers geometry on the object's origin (`[0,0,0]` local center). Setting custom corner pivots (`Origin to Bottom-Left`) is `not_supported` via v1 tools; offset module locations by half-extents during assembly, or instruct the user to snap the 3D cursor to a corner vertex and run `Object -> Set Origin -> Origin to 3D Cursor` in Blender UI before export.
4. Add consistent chamfered silhouettes with `scenesmith.add_modifier` (`BEVEL`, `width: 0.005–0.01`, `segments: 1`, `limit_method: "ANGLE"`) and `WEIGHTED_NORMAL` where needed.
5. Group kit assets cleanly via `scenesmith.organize_collections` (dry-run -> confirm) into `Kit_Modules`, unwrap with `scenesmith.unwrap_uvs` (`SMART_PROJECT` or `CUBE_PROJECT` with matching `cube_size` for consistent world-space texel density), and audit with `scenesmith.audit_mesh` and `scenesmith.audit_uvs`.
6. Run `scenesmith.validate_scene` (`profile: "GAME_EXPORT"`) prior to batch or per-module `scenesmith.export_asset`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — verify connectivity and metric unit settings.
- `scenesmith.create_primitive` / `scenesmith.duplicate_object` — build base modular tiles and shared variants.
- `scenesmith.transform_object` — snap modules to exact grid increments (`WORLD` space).
- `scenesmith.add_modifier` — add uniform `BEVEL` / `WEIGHTED_NORMAL` across kit pieces.
- `scenesmith.organize_collections` / `scenesmith.rename_objects` — enforce kit collection and `SM_` naming.
- `scenesmith.unwrap_uvs` / `scenesmith.audit_uvs` — verify consistent UV scale across modules.
- `scenesmith.validate_scene` / `scenesmith.export_asset` — preflight (`GAME_EXPORT`) and export (`GLB`/`FBX`/`USD`).

## Safety and rollback
- Verify `scale == [1.0, 1.0, 1.0]` on every module before export (guide manual `Ctrl+A -> Apply Scale` if non-unit scale was used on primitives).
- Save a versioned checkpoint (`scenesmith.save_checkpoint`) before applying modifiers or batch-exporting.

## Validation checklist
- All kit pieces match exact grid-multiple dimensions (`inspect_object.dimensions`).
- `audit_mesh` shows clean topology and `audit_uvs` shows uniform texel density (`CUBE_PROJECT` or matching unwrap scale).
- `validate_scene` (`GAME_EXPORT`) passes without critical failures.

## Example request
"Build a modular sci-fi corridor kit on a 2m grid (2m floor tile, 2m x 3m wall panel, and corner pillar) in `Kit_Corridor`, with cube-projected UVs ready for export."

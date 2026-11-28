---
name: units-and-scale
description: Audit scene unit system, real-world object dimensions, and unapplied object scales before modeling, physics, or game/3D-print export.
---

## When to use
Use this skill before modeling to real-world specs, exporting to Unreal/Unity/Godot (`FBX`/`GLB`/`USD`), slicing for 3D printing (`STL`), or diagnosing modifier/bevel/UV distortion caused by non-uniform scale.

## Required inputs
- Target real-world unit expectations (e.g., metric meters for Blender/GLTF/Godot, centimeters/0.01 scale for Unreal FBX, millimeters for 3D printing) and expected dimensions of hero objects.

## Workflow
1. Verify connectivity with `scenesmith.ping`.
2. Call `scenesmith.get_scene_summary` and examine `units` (`system`, `length_unit`, `scale_length`) alongside `warnings` for unapplied non-unit scale.
3. Run `scenesmith.validate_scene` with the appropriate profile (`GENERAL`, `GAME_EXPORT`, or `PRINT_3D`) to list all `UNAPPLIED_SCALE` targets.
4. Paginate objects with `scenesmith.list_objects` and inspect key assets using `scenesmith.inspect_object` to compare `scale` (`[sx, sy, sz]`) against `dimensions` (in meters).
5. Identify which fixes are supported vs manual:
   - If an object merely needs uniform or axis scaling adjustments at object level, use `scenesmith.transform_object` (`mode: "SET"` or `"OFFSET"`, `scale: [...]`).
   - Note that modifying `scene.unit_settings` (`system`, `scale_length`, `length_unit`) and running `Apply Scale` (`Ctrl+A -> Scale`) to bake scale into mesh vertices are `not_supported` via v1 typed tools.
6. If exporting without applying scale in Blender UI, check `scenesmith.export_asset` `global_scale` (`0.001..1000.0`) or guide the user to run `Object -> Apply -> Scale` (`Ctrl+A`) in Blender first, then re-inspect.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.get_scene_summary` — inspect `units` (`system`, `length_unit`, `scale_length`) and scale warnings.
- `scenesmith.validate_scene` — identify `UNAPPLIED_SCALE` across meshes.
- `scenesmith.list_objects` / `scenesmith.inspect_object` — read per-object `scale` and `dimensions`.
- `scenesmith.transform_object` — adjust object-level transform scale (`scale` components must be non-zero).
- `scenesmith.export_asset` — apply `global_scale` during `GLB`/`GLTF`/`FBX`/`STL`/`USD` export when appropriate.

## Safety and rollback
- Always `scenesmith.save_checkpoint` before asking the user to apply scale (`Ctrl+A`), since baking scale alters bevel/solidify widths and physics/modifier proportions.
- Never claim `Apply Scale` or `unit_settings` changes were executed automatically; clearly instruct the user to perform those in Blender UI (`Scene Properties -> Units` or `Ctrl+A -> Scale`), then re-verify with `inspect_object`.

## Validation checklist
- Scene `units` (`system`, `length_unit`, `scale_length`) match target pipeline requirements.
- Hero objects have `scale: [1.0, 1.0, 1.0]` (after manual `Ctrl+A` if needed) and realistic `dimensions`.
- `validate_scene` reports zero `UNAPPLIED_SCALE` warnings on export targets.

## Example request
"Check if this scene's units and object scales are ready for Unreal Engine FBX export, and flag anything with unapplied scale."

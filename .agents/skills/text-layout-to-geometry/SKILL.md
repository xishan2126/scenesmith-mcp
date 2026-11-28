---
name: text-layout-to-geometry
description: Audit existing Blender FONT objects, check font dependencies, and guide manual text-to-mesh conversion before beveling, UVs, and export.
---

## When to use
Use this skill when a scene contains 3D typography (`FONT` objects for signage, logos, keycaps, plaques) that needs font-dependency verification, material assignment, bevel/extrude finishing, or conversion to a clean `MESH` for game export or 3D printing.

## Required inputs
- Name of existing `FONT` object(s) (or sign/logo text requirements if starting from scratch).
- Target deliverable (render-ready sign, game `GLB`/`FBX`, or `PRINT_3D` `STL`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and check `scenesmith.get_scene_summary`.
2. Discover existing text objects via `scenesmith.list_objects` (`type_filter: "FONT"`).
   - **Honest v1 boundary:** Creating new `FONT` objects (`Shift+A -> Text`), editing text strings, changing font alignment/spacing, and running `Object -> Convert -> Mesh` are `not_supported` via v1 typed tools. If no `FONT` object exists yet, guide the user to create and style the Text object in Blender (`Shift+A -> Text`, set `Extrude`/`Bevel` in Object Data Properties, then `Object -> Convert -> Mesh` if mesh output is required).
3. Inspect existing `FONT` objects with `scenesmith.inspect_object` to verify `location`, `rotation_euler_deg`, `scale`, `dimensions`, and `materials`.
4. Audit external font files using `scenesmith.get_project_dependencies` (`fonts` list: `name`, `filepath`, `packed`) so custom `.ttf`/`.otf` fonts won't break on handoff.
5. Position/orient text objects cleanly with `scenesmith.transform_object` and assign materials (`scenesmith.create_material` + `scenesmith.assign_material`).
6. Once the user manually converts `FONT` -> `MESH` (required for `audit_mesh`, `merge_vertices`, `unwrap_uvs`, and `STL`/`FBX` clean topology), run `scenesmith.merge_vertices` (dry-run -> confirm, as Blender text conversion often leaves overlapping vertices), `scenesmith.recalculate_normals`, `scenesmith.audit_mesh`, and `scenesmith.unwrap_uvs`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — verify connectivity and scene context.
- `scenesmith.list_objects` (`type_filter: "FONT"`) — find text objects in the scene.
- `scenesmith.inspect_object` — check transforms, materials, and modifiers on `FONT` objects.
- `scenesmith.get_project_dependencies` — audit external font file paths and packing status.
- `scenesmith.transform_object` — place and orient signage cleanly.
- `scenesmith.assign_material` — attach metal/emission/plastic materials.
- `scenesmith.merge_vertices` / `scenesmith.recalculate_normals` / `scenesmith.audit_mesh` — clean up converted text meshes.

## Safety and rollback
- Save a checkpoint (`scenesmith.save_checkpoint`) before converting `FONT` to `MESH`, since text strings become non-editable after conversion.
- Failure mode: converted Blender `FONT` meshes frequently have dense triangles, zero-area slivers, and duplicate boundary vertices; always run `audit_mesh` and `merge_vertices` (`0.0001m`) before adding `BEVEL` or exporting `STL`.

## Validation checklist
- All external fonts in `get_project_dependencies.fonts` are packed or present on disk.
- Post-conversion meshes have zero `loose_vertices` and unified outward normals.
- Text objects/meshes sit at clean transforms and are grouped in their target collection.

## Example request
"Check the `Sign_NeonText` font object in my scene, verify its font file dependency, and walk me through converting and cleaning it for GLB export."

---
name: object-inspector
description: Perform a deep read-only inspection of a named Blender object's transforms, modifiers, materials, topology, and UV layers.
---

## When to use
Use this skill before modifying, parenting, shading, UV-unwrapping, or exporting a specific object, or when diagnosing unexpected shading, scaling, or modifier behavior on a named asset.

## Required inputs
- Exact `name` of the target object (max 64 chars; discover via `scenesmith.list_objects` if unknown).
- Whether deep mesh topology or UV diagnostics are also needed (`MESH` objects only).

## Workflow
1. Confirm connectivity with `scenesmith.ping` (if not already verified in-session).
2. Call `scenesmith.inspect_object` with the target `name`. Review `type`, `parent`, `collections`, `location`, `rotation_euler_deg`, `scale`, `dimensions`, `hide_viewport`, `hide_render`, `modifiers`, `materials`, `data_name`, and `data_users`.
3. Branch by object `type`:
   - For `MESH`: inspect `mesh_stats` (`vertices`, `edges`, `polygons`, `uv_layers`, `active_uv`), run `scenesmith.audit_mesh` for manifold/ngon/loose-element counts, and run `scenesmith.audit_uvs` if `uv_layers` is non-empty.
   - For `CAMERA`: review `camera` block (`type`, `lens`, `clip_start`, `clip_end`, `dof_enabled`).
   - For `LIGHT`: review `light` block (`light_type`, `energy`, `color`).
4. If the object uses Geometry Nodes or materials with shader trees, call `scenesmith.inspect_node_tree` (`target_type: "GEOMETRY_MODIFIER"` or `"MATERIAL"`) to verify node connectivity.
5. Present a structured diagnostic report distinguishing object-level state (unapplied `scale != [1,1,1]`, viewport/render visibility mismatch) from mesh-level issues.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.list_objects` — resolve partial names via `name_contains` if exact name is unknown.
- `scenesmith.inspect_object` — retrieve transform, modifier stack, material slots, and type-specific data.
- `scenesmith.audit_mesh` — quantify non-manifold edges, ngons, degenerate faces, and islands on `MESH` objects.
- `scenesmith.audit_uvs` — inspect active or named UV layer bounds, overlaps, and density ratio.
- `scenesmith.inspect_node_tree` — inspect attached Geometry Nodes modifiers or assigned materials.

## Safety and rollback
- Read-only inspection; zero risk to scene state.
- Failure mode: `inspect_object` does not list individual vertex coordinates or vertex-group weights (`not_supported` in v1); report aggregate `mesh_stats` and `audit_mesh` metrics accurately without fabricating per-vertex data.

## Validation checklist
- Exact object name, datablock sharing (`data_users`), and collection membership are confirmed.
- Unapplied scale, hidden render flags (`hide_render != hide_viewport`), and unlinked material slots (`None`) are explicitly flagged.
- Mesh and UV audits are run whenever `type == "MESH"`.

## Example request
"Inspect `Hero_Chair_01` completely—tell me its scale, modifiers, material slots, mesh topology health, and UV status."

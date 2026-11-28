---
name: boolean-modeling
description: Cut, union, or intersect hard-surface meshes non-destructively using typed Boolean modifiers, cutter cleanup, and post-cut topology audits.
---

## When to use
Use this skill when carving vents, slots, recesses, or compound hard-surface cutouts into a base mesh using a secondary cutter mesh (`DIFFERENCE`, `UNION`, or `INTERSECT`).

## Required inputs
- Base `MESH` object name and cutter `MESH` object name (or dimensions to create a primitive cutter).
- Boolean `operation` (`DIFFERENCE`, `UNION`, or `INTERSECT`) and preferred `solver` (`EXACT`, `FLOAT`, or `MANIFOLD`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect both base and cutter objects using `scenesmith.inspect_object` and `scenesmith.audit_mesh`.
2. Verify preconditions that prevent boolean failures:
   - Both meshes should be watertight (`non_manifold_edges: 0`, `boundary_edges: 0`) with outward normals (`scenesmith.recalculate_normals`).
   - If the cutter does not exist yet, create it with `scenesmith.create_primitive` in a `Cutters` collection and position it via `scenesmith.transform_object`.
3. Add the boolean modifier on the base object using `scenesmith.add_modifier`:
   - `modifier_type: "BOOLEAN"`
   - `params: {"operation": "DIFFERENCE" | "UNION" | "INTERSECT", "solver": "EXACT" | "MANIFOLD" | "FLOAT", "object_name": "<cutter>"}`
   - Prefer `EXACT` (or `MANIFOLD` on Blender 5.2+ for watertight solids) when coplanar faces occur; switch via `scenesmith.configure_modifier` to `FLOAT` if `EXACT` creates artifacts on non-watertight shells.
4. Note limitation: setting a cutter object's `display_type = 'WIRE'` or disabling `hide_render` on a single cutter automatically is `not_supported` in v1 (`inspect_object` reads visibility, `delete_objects` removes objects). Remind the user to switch the cutter viewport display to Wire in Object Properties if they want to preview cuts clearly, and exclude the `Cutters` collection from final renders.
5. When ready to finalize, save a checkpoint (`scenesmith.save_checkpoint`), apply the modifier via `scenesmith.apply_modifier` (dry-run -> `confirm_token`), optionally delete the obsolete cutter (`scenesmith.delete_objects` dry-run -> confirm), and run `scenesmith.audit_mesh` to inspect resulting ngons or non-manifold edges.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.audit_mesh` — verify watertight meshes and transforms before/after boolean ops.
- `scenesmith.create_primitive` / `scenesmith.transform_object` — create and position primitive cutters.
- `scenesmith.recalculate_normals` — ensure consistent outward normals on base and cutter.
- `scenesmith.add_modifier` / `scenesmith.configure_modifier` — add and tune `BOOLEAN` (`operation`, `solver`, `object_name`).
- `scenesmith.apply_modifier` / `scenesmith.delete_objects` — dry-run and commit destructive bake and cutter removal.
- `scenesmith.save_checkpoint` — snapshot scene before applying booleans.

## Safety and rollback
- Never delete the cutter before `apply_modifier` succeeds! Always `save_checkpoint` prior to `apply_modifier`.
- Failure mode: boolean cuts frequently introduce ngons and tiny sliver triangles; run `audit_mesh` immediately after applying and consider `TRIANGULATE` or manual support-loop cleanup before SubD or game export.

## Validation checklist
- Base and cutter have clean normals and watertight topology prior to boolean execution.
- `BOOLEAN` solver (`FLOAT`/`EXACT`/`MANIFOLD`) produces clean geometry without disappearing faces.
- Post-apply `audit_mesh` checks `non_manifold_edges == 0` and `degenerate_faces == 0`.

## Example request
"Cut a 0.2m wide rectangular vent slot through `Armor_Plate` using a `DIFFERENCE` boolean and `EXACT` solver, then verify the mesh stays manifold."

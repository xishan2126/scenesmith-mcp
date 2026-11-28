---
name: topology-repair
description: Diagnose and repair non-manifold edges, duplicate vertices, loose geometry, and degenerate faces prior to 3D printing, beveling, or export.
---

## When to use
Use this skill when a mesh fails `PRINT_3D` or `GAME_EXPORT` validation, shows z-fighting/double vertices, fails boolean/bevel operations, or reports non-manifold/loose-element errors in `audit_mesh`.

## Required inputs
- Target `MESH` object name.
- Desired repair threshold (`merge_vertices` distance in meters, default `0.0001`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the target object via `scenesmith.inspect_object` (`scale`, `modifiers`, `mesh_stats`).
2. Run `scenesmith.audit_mesh` to establish exact fault counts:
   - `non_manifold_edges`
   - `boundary_edges` (open holes; critical if `watertight` is required for 3D print)
   - `loose_vertices` and `loose_edges`
   - `degenerate_faces` (area `< 1e-8`)
   - `ngons` and `disconnected_islands`
3. Save a recovery checkpoint with `scenesmith.save_checkpoint` before mutating geometry.
4. Run SceneSmith's supported automated repairs:
   - **Weld duplicate/split vertices:** Call `scenesmith.merge_vertices` (`distance: 0.0001`, or `0.0005` for coarse CAD imports; range `0.0..1.0`) without `confirm_token` first. Review `before_vertices`, `after_vertices`, and `vertices_to_merge` with the user, then commit with `confirm_token`.
   - **Unify normals:** Call `scenesmith.recalculate_normals` (`inside: false`).
5. Re-run `scenesmith.audit_mesh` immediately to measure remaining faults.
6. For remaining faults that are `not_supported` via v1 typed tools—specifically filling open `boundary_edges` (`F` / `Grid Fill`), deleting stray `loose_vertices`/`loose_edges` (`Select -> Select All by Trait -> Loose Geometry`), dissolving `degenerate_faces`, or separating internal intersecting shells—give the user exact Blender Edit Mode cleanup steps, then re-audit with `audit_mesh` and `validate_scene` (`PRINT_3D` or `GAME_EXPORT`).

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — check modifiers and unapplied scale.
- `scenesmith.audit_mesh` — quantify manifold, boundary, loose, ngon, and degenerate faults before/after repair.
- `scenesmith.save_checkpoint` — snapshot `.blend` before welding vertices.
- `scenesmith.merge_vertices` — dry-run and weld coincident vertices (`0.0..1.0` meters).
- `scenesmith.recalculate_normals` — ensure consistent outward winding.
- `scenesmith.validate_scene` — verify `PRINT_3D` / `GAME_EXPORT` readiness post-repair.

## Safety and rollback
- Never commit `merge_vertices` with a large `distance` (`> 0.001`) without inspecting `vertices_to_merge` in dry-run output—excessive thresholds collapse fine bevels or thin walls.
- Failure mode: active modifiers (`MIRROR`, `SOLIDIFY`, `BOOLEAN`) are evaluated dynamically; `audit_mesh` inspects the base mesh data, so check whether a fault lives in base mesh vs unapplied modifier stack.

## Validation checklist
- `merge_vertices` dry-run vertex delta was reviewed before committing.
- Post-repair `audit_mesh` confirms `non_manifold_edges: 0`, `loose_vertices: 0`, `loose_edges: 0`, and `watertight: true` (if 3D printing).
- `recalculate_normals` completed without errors.

## Example request
"Diagnose why `Bracket_CAD` fails `PRINT_3D` validation, weld any duplicate vertices, fix normals, and tell me what manual hole-filling remains."

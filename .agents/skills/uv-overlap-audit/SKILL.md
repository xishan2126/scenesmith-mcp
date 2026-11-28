---
name: uv-overlap-audit
description: Detect overlapping UV islands, out-of-bounds UV loops, and collapsed UV faces before baking, painting, or game-engine lightmapping.
---

## When to use
Use this skill before baking normal/AO/curvature maps, exporting `Lightmap` UVs, or troubleshooting dark artifacts and bleeding textures caused by overlapping islands or `[0, 1]` boundary spills.

## Required inputs
- Target `MESH` object name and `uv_layer` (defaults to active UV layer).
- Whether overlaps are strictly forbidden (bakes/lightmaps) or intentionally stacked (mirrored trim sheets).

## Workflow
1. Verify connectivity with `scenesmith.ping` and check UV layers via `scenesmith.inspect_object`.
2. Run `scenesmith.audit_uvs` on the target `uv_layer` and examine:
   - `overlapping_island_bbox_pairs`: number of distinct UV island pairs whose bounding boxes intersect.
   - `out_of_unit_tile_loops`: count of UV loops outside `[-1e-4, 1.0 + 1e-4]`.
   - `uv_bounds`: exact `[min_u, min_v]` and `[max_u, max_v]`.
   - `zero_area_uv_faces`: collapsed UV faces that cause bake rays to fail.
3. Understand the heuristic honestly: `overlapping_island_bbox_pairs` tests **axis-aligned bounding-box** intersections between islands. Concave or diagonal islands (e.g., an L-shaped island cradling a small square) can trigger a non-zero bbox overlap count even when actual polygon pixels do not overlap. Advise the user to verify flagged cases visually via `UV Editor -> Select -> Select Overlap` (`not_supported` in v1 tools) if bbox count is small.
4. Resolve confirmed overlaps or out-of-bounds loops:
   - If islands simply drifted outside `[0, 1]` or collided due to manual placement, run `scenesmith.pack_uvs` (`margin: 0.02`, `rotate: true`).
   - If `zero_area_uv_faces > 0`, re-unwrap with `scenesmith.unwrap_uvs` (`SMART_PROJECT` or seam-based `ANGLE_BASED`).
5. Re-run `scenesmith.audit_uvs` and `scenesmith.validate_scene` (`GAME_EXPORT` if targeting engine export).

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — list available `uv_layers` (`UVMap`, `Lightmap`, etc.).
- `scenesmith.audit_uvs` — report `overlapping_island_bbox_pairs`, `out_of_unit_tile_loops`, `uv_bounds`, and `zero_area_uv_faces`.
- `scenesmith.pack_uvs` — repack islands cleanly within `[0, 1]` with padding.
- `scenesmith.unwrap_uvs` — rebuild UVs when `zero_area_uv_faces` or missing UVs exist.
- `scenesmith.validate_scene` — run `GAME_EXPORT` preflight.

## Safety and rollback
- Save a checkpoint (`scenesmith.save_checkpoint`) before repacking any UV layer that already has baked textures or intentional stacked mirror islands (`pack_uvs` unstacks islands unless intentionally kept out of `[0,1]` in Blender UI).

## Validation checklist
- `out_of_unit_tile_loops == 0` for single-tile and lightmap UVs.
- `zero_area_uv_faces == 0`.
- `overlapping_island_bbox_pairs == 0` (or visually cleared in Blender's UV Editor for concave nested shapes).

## Example request
"Audit the `Lightmap` UV layer on `Hallway_Trim` for overlapping islands or out-of-bounds coordinates and repack if needed."

---
name: uv-island-packing
description: Pack UV islands cleanly inside the [0, 1] UV tile with bleed-safe margins, rotation control, and post-pack bounds/overlap verification.
---

## When to use
Use this skill after unwrapping, combining islands, or fixing out-of-bounds/overlapping UVs before texture painting, baking, or lightmap generation.

## Required inputs
- Target `MESH` object name (must already have at least one UV layer).
- Target texture resolution (`512`, `1024`, `2048`, `4096`) to select bleed-safe `margin` (`0.0..0.25`), and whether island rotation (`rotate: true/false`) is allowed.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the object via `scenesmith.inspect_object` to confirm `mesh_stats.uv_layers`.
2. Run `scenesmith.audit_uvs` on the target `uv_layer` before packing to capture baseline `island_count`, `uv_bounds`, `total_uv_area`, `out_of_unit_tile_loops`, `overlapping_island_bbox_pairs`, and `texel_density_max_min_ratio`.
3. Select appropriate `pack_uvs` parameters:
   - `margin`: `0.008–0.015` for `4K`, `0.015–0.025` for `2K`, `0.03–0.05` for `512/1K` or mipmap-heavy lightmaps (allowed `0.0..0.25`).
   - `rotate`: `true` for higher packing efficiency (`total_uv_area` closer to `0.65–0.80`); `false` when anisotropic brushed metal, wood grain, or trim-sheet orientation must stay upright.
4. Execute `scenesmith.pack_uvs` (`object_name`, `margin`, `rotate`, `uv_layer`).
5. Re-run `scenesmith.audit_uvs` to verify `out_of_unit_tile_loops == 0` and `uv_bounds` inside `[0.0, 1.0]`.
6. Note limitation: multi-object simultaneous UV atlas packing (`Select multiple objects -> Edit Mode -> Pack Islands`) and pinning individual islands (`P`) are `not_supported` via `pack_uvs` (which operates on one object at a time); guide the user in Blender's UV Editor if packing a shared multi-object atlas.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — verify target `uv_layers` exist.
- `scenesmith.audit_uvs` — measure UV bounds, coverage area, overlaps, and density ratio before and after packing.
- `scenesmith.pack_uvs` — pack islands into `[0, 1]` with `margin` (`0.0..0.25`) and `rotate` flag.

## Safety and rollback
- Save a checkpoint (`scenesmith.save_checkpoint`) if the object has hand-tuned UVs for an existing texture, because `pack_uvs` moves/scales all islands and invalidates previously painted textures.
- Failure mode: `pack_uvs` does not average texel density across islands if Blender's operator option isn't exposed—check `texel_density_max_min_ratio` after packing and warn if `pack_uvs` kept disparate island scales or if concave L-shaped bounding boxes still report `overlapping_island_bbox_pairs > 0` despite valid margins.

## Validation checklist
- `out_of_unit_tile_loops == 0` and `uv_bounds.min >= [0, 0]`, `uv_bounds.max <= [1, 1]`.
- `margin` matches target mipmap/bake resolution (`0.008–0.05`).
- `rotate: false` was honored if directional grain/anisotropy was required.

## Example request
"Pack the UVs on `Weapon_Grip` into the unit tile with a 2K-safe 0.02 margin and allow rotation, then verify bounds and utilization."

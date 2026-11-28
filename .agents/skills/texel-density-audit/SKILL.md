---
name: texel-density-audit
description: Audit per-face UV texel density variation across a mesh, flag stretched or undersized islands, and fix mismatched UV scaling.
---

## When to use
Use this skill when textures look blurry on some faces and crisp on others, before baking or lookdev across hero props, or when checking consistency across modular kit pieces.

## Required inputs
- Target `MESH` object name(s) and optional `uv_layer`.
- Target texel-density tolerance (e.g., `texel_density_max_min_ratio <= 1.5` for hero assets, `<= 2.5` for general props).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect target object(s) via `scenesmith.inspect_object` (`scale`, `dimensions`, `mesh_stats.uv_layers`).
2. Flag unapplied non-unit `scale` (`scale != [1,1,1]`) immediately: `audit_uvs` computes `sqrt(uv_area / face_area)` in local mesh space, so non-uniform object scale hides true world-space UV stretching!
3. Run `scenesmith.audit_uvs` on each target mesh and inspect:
   - `texel_density_max_min_ratio` (ratio of highest-density face to lowest-density face; `1.0` = perfectly uniform).
   - `zero_area_uv_faces` (collapsed/un-unwrapped faces with `uv_area < 1e-9`).
   - `total_uv_area` (for `[0, 1]` packed assets, low values `< 0.35` waste texture pixels).
4. Interpret and act:
   - If `zero_area_uv_faces > 0` or `texel_density_max_min_ratio > 2.5` on a fresh asset, re-unwrap with `scenesmith.unwrap_uvs` (`SMART_PROJECT` or `CUBE_PROJECT` with identical `cube_size` across modular parts) followed by `scenesmith.pack_uvs`.
   - **Honest v1 boundary:** `Average Islands Scale` (`UV -> Average Islands Scale`) and intentional per-island texel overrides (e.g., shrinking hidden bottom faces or boosting hero decals) are `not_supported` as standalone typed tools; guide the user to run `UV -> Average Islands Scale` in Blender's UV Editor when preserving existing seam layouts.
5. Re-run `scenesmith.audit_uvs` after any unwrap/pack adjustment to verify improved `texel_density_max_min_ratio` and `total_uv_area`.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — verify `[1, 1, 1]` scale and UV layer names.
- `scenesmith.audit_uvs` — compute `texel_density_max_min_ratio`, `zero_area_uv_faces`, and `total_uv_area`.
- `scenesmith.unwrap_uvs` / `scenesmith.pack_uvs` — re-project (`CUBE_PROJECT` / `SMART_PROJECT`) and pack when density mismatch requires full re-unwrap.

## Safety and rollback
- Save a checkpoint (`scenesmith.save_checkpoint`) before running `unwrap_uvs` on textured assets, as re-unwrapping replaces existing UV coordinates.
- Failure mode: tiny chamfer/bevel micro-faces can skew `texel_density_max_min_ratio` upward; check `audit_mesh` for sliver/degenerate faces alongside `audit_uvs`.

## Validation checklist
- Object `scale` is `[1.0, 1.0, 1.0]` so local density matches world density.
- `zero_area_uv_faces == 0`.
- `texel_density_max_min_ratio` and `total_uv_area` are reported accurately and within project threshold.

## Example request
"Audit the texel density across `Corridor_Wall` and `Corridor_Floor` and tell me if any faces have zero UV area or bad density ratios."

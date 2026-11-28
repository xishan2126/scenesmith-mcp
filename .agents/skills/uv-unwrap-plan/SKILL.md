---
name: uv-unwrap-plan
description: Choose the optimal UV unwrapping strategy, verify mesh scale and seams, execute typed unwraps, and audit resulting UV islands.
---

## When to use
Use this skill when unwrapping a new mesh or rebuilding broken UVs for texturing, baking, or lightmapping—selecting between `SMART_PROJECT`, `CUBE_PROJECT`, `ANGLE_BASED`, and `CONFORMAL` modes.

## Required inputs
- Target `MESH` object name and intended use (baked hero asset, architectural trim/tileable texture, organic mesh, or secondary `Lightmap` UV layer).
- Optional target `uv_layer` name (defaults to active `UVMap`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the object via `scenesmith.inspect_object` (`scale`, `mesh_stats.uv_layers`, `modifiers`) and `scenesmith.audit_mesh`.
2. Verify pre-unwrap readiness:
   - Check `scale == [1.0, 1.0, 1.0]`; non-uniform scale stretches UV aspect ratios. If non-unit, advise manual `Ctrl+A -> Apply Scale` in Blender UI before unwrapping.
   - Fix `loose_vertices`, `non_manifold_edges`, or duplicate seams (`merge_vertices` dry-run -> confirm) before unwrapping.
3. Select the unwrap mode based on asset type:
   - **Hard-surface / quick automated islands:** `mode: "SMART_PROJECT"`, `angle_limit_deg: 66.0` (`1.0..89.0`), `island_margin: 0.02` (`0.0..0.25`; use `0.03–0.04` for 1K–2K bakes).
   - **Architectural / modular world-scale tiling:** `mode: "CUBE_PROJECT"`, `cube_size: 1.0` (`0.01..100.0`).
   - **Organic / seam-driven hero mesh:** `mode: "ANGLE_BASED"` (or `"CONFORMAL"` for rigid low-distortion planes), noting that manual Edit Mode seams must already exist (`not_supported` via v1 tools).
4. Execute `scenesmith.unwrap_uvs` with the chosen `mode` and optional `uv_layer`.
5. Run `scenesmith.pack_uvs` (`margin: 0.02`, `rotate: true`) if `CUBE_PROJECT` or post-unwrap islands need `[0, 1]` packing, then run `scenesmith.audit_uvs` to check `zero_area_uv_faces`, `out_of_unit_tile_loops`, `overlapping_island_bbox_pairs`, and `texel_density_max_min_ratio`.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.audit_mesh` — check scale, existing UV layers, and topology health.
- `scenesmith.unwrap_uvs` — run `SMART_PROJECT`, `CUBE_PROJECT`, `ANGLE_BASED`, or `CONFORMAL` on a named or active UV layer.
- `scenesmith.pack_uvs` — pack UV islands into `[0, 1]` with margin and rotation control.
- `scenesmith.audit_uvs` — inspect island count, bounds, overlaps, zero-area faces, and density ratio.

## Safety and rollback
- Unwrapping overwrites the target `uv_layer` coordinates; if preserving an existing layout (e.g., creating a secondary `Lightmap` layer), pass a new `uv_layer` name (`uv_layer: "Lightmap"`) so `UVMap` stays intact, and call `scenesmith.save_checkpoint` beforehand.
- Failure mode: `ANGLE_BASED` without any seams collapses a closed mesh into heavy distortion or single-island overlap; confirm seams exist or switch to `SMART_PROJECT`.

## Validation checklist
- Object scale is `[1.0, 1.0, 1.0]` prior to unwrapping.
- `audit_uvs` confirms `has_uvs: true`, `zero_area_uv_faces: 0`, and `out_of_unit_tile_loops: 0` (for packed single-tile layouts).
- `texel_density_max_min_ratio` is reasonable for the asset class.

## Example request
"Unwrap `Storage_Crate` onto a clean `UVMap` with 0.03 margin for 2K baking, and also create a secondary `Lightmap` UV layer."

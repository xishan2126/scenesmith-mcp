---
name: texture-bake-preflight
description: Audit high-poly and low-poly meshes, scale, normals, UVs, and material setups to eliminate texture baking artifacts before baking in Blender.
---

## When to use
Use this skill right before baking Normal, Ambient Occlusion, Curvature, or Diffuse maps (especially high-to-low poly or multi-material-to-atlas bakes) to catch errors that cause black spots, ray misses, or skewed projection.

## Required inputs
- Low-poly target `MESH` object name (and high-poly source `MESH` object name if doing Selected-to-Active baking).
- Target bake resolution (`1024`, `2048`, `4096`) and map types (`Normal`, `AO`, `Roughness`, `Diffuse`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect `scenesmith.get_scene_summary` (`render_engine`; Cycles is required for Blender texture baking).
2. Inspect both `<Asset>_Low` and `<Asset>_High` with `scenesmith.inspect_object`:
   - Confirm world-space alignment (`location`, `rotation_euler_deg`, and overlapping bounding `dimensions`).
   - Flag any non-unit `scale != [1.0, 1.0, 1.0]` for manual `Ctrl+A -> Apply Scale`, because unapplied scale warps cage extrusion and ray distances.
   - Check modifier stacks (`SUBSURF`, `MIRROR`, `BEVEL`, `WEIGHTED_NORMAL`) to ensure `show_render` matches desired bake geometry.
3. Audit low-poly topology via `scenesmith.audit_mesh`: check `non_manifold_edges: 0`, `loose_vertices: 0`, `degenerate_faces: 0`, and run `scenesmith.recalculate_normals` (`inside: false`) on both low and high meshes so rays don't hit backfaces.
4. Audit low-poly UVs via `scenesmith.audit_uvs`:
   - Confirm `has_uvs: true`, `zero_area_uv_faces: 0`, `out_of_unit_tile_loops: 0`, and `overlapping_island_bbox_pairs: 0` (stacked mirrored islands must be offset `+1` in U manually in Blender's UV Editor so they don't overwrite during bake).
5. Inspect materials via `scenesmith.inspect_node_tree` and verify Cycles is active or ready via `scenesmith.configure_render` (`engine: "CYCLES"`, `samples: 16–64` for clean bake noise).

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — verify connectivity and active render engine.
- `scenesmith.inspect_object` — verify alignment, `scale`, `dimensions`, and modifiers on low/high objects.
- `scenesmith.audit_mesh` / `scenesmith.recalculate_normals` — ensure clean geometry and outward normals.
- `scenesmith.audit_uvs` — confirm non-overlapping `[0, 1]` UVs with zero collapsed faces.
- `scenesmith.inspect_node_tree` — confirm low-poly material has an active node tree ready for an unlinked bake target `Image Texture` node.
- `scenesmith.configure_render` — set `engine: "CYCLES"` and sample budget.

## Safety and rollback
- Save a versioned checkpoint (`scenesmith.save_checkpoint`) before repacking UVs or normalizing high/low transforms.
- Note boundary: actual bake execution is `not_supported` in v1 tools; this preflight ensures the Blender scene won't waste bake time on corrupted inputs.

## Validation checklist
- Low and high meshes share world position/orientation and `[1.0, 1.0, 1.0]` scale.
- Low-poly `audit_mesh` reports `non_manifold_edges: 0` and `degenerate_faces: 0`.
- Low-poly `audit_uvs` reports `out_of_unit_tile_loops: 0`, `zero_area_uv_faces: 0`, and zero unintended overlaps.
- Render engine is `CYCLES`.

## Example request
"Run a complete texture bake preflight on `Crate_High` and `Crate_Low` before I bake a 2K tangent-space normal map in Cycles."

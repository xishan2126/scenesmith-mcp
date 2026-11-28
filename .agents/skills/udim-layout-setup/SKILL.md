---
name: udim-layout-setup
description: Plan multi-tile UDIM UV layouts, inspect out-of-unit-tile UV bounds via audit_uvs, and guide manual UDIM tile placement and image linking.
---

## When to use
Use this skill when a hero film/VFX asset or large environment prop requires multiple UV tiles (`1001`, `1002`, `1003`...) for higher texel density instead of squeezing everything into one `[0, 1]` tile.

## Required inputs
- Target `MESH` object name and desired number/purpose of UDIM tiles (e.g., `1001` Body, `1002` Head, `1003` Gear).
- Target per-tile resolution and margin.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the object via `scenesmith.inspect_object` (`mesh_stats.uv_layers`, `materials`, `scale`).
2. Run `scenesmith.audit_uvs` to check existing UV bounds (`uv_bounds.min`, `uv_bounds.max`), `island_count`, `out_of_unit_tile_loops`, and `texel_density_max_min_ratio`.
3. **Honest v1 boundary:**
   - `scenesmith.pack_uvs` always packs all islands into the single `[0, 1]` tile (`1001`), and `scenesmith.connect_texture` loads standard `FILE` images without setting `img.source = 'TILED'` or configuring UDIM tile grids.
   - Moving selected UV islands by integer U offsets (`+1.0`, `+2.0` for `1002`, `1003`), packing per-tile (`Pack Islands` per selection), and configuring `Tiled` UDIM image sequences (`<UDIM>`/`1001`) are `not_supported` via v1 typed tools.
4. Show how SceneSmith assists cleanly around the manual UDIM steps:
   - Use `scenesmith.unwrap_uvs` (`ANGLE_BASED` or `SMART_PROJECT`, `island_margin: 0.02`) to generate clean distortion-free base islands first.
   - Guide the user in Blender's UV Editor (`N -> View -> Grid -> Tile Grid X/Y`) to split islands into tiles `1001` (`U: 0..1`), `1002` (`U: 1..2`), `1003` (`U: 2..3`), average island scale (`UV -> Average Islands Scale`), and pack each tile individually.
   - After manual tile layout, call `scenesmith.audit_uvs` to confirm `uv_bounds.max[0]` reflects the intended tile span (e.g., `~2.98` for 3 tiles) and `zero_area_uv_faces == 0`—noting that `out_of_unit_tile_loops > 0` is **expected** for UDIM tiles beyond `1001`.
   - Remind the user NOT to run `scenesmith.validate_scene` (`GAME_EXPORT`) expecting zero out-of-tile warnings if the target game engine doesn't support UDIMs.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — verify `uv_layers` and scale.
- `scenesmith.unwrap_uvs` — generate initial clean UV islands (`ANGLE_BASED` / `SMART_PROJECT`).
- `scenesmith.audit_uvs` — verify `uv_bounds` span, `zero_area_uv_faces`, and `texel_density_max_min_ratio` after manual tile arrangement.
- `scenesmith.save_checkpoint` — snapshot `.blend` before multi-tile UV edits.

## Safety and rollback
- Never run `scenesmith.pack_uvs` after manually arranging UDIM tiles—it will collapse all tiles back into `1001` (`[0, 1]`)!
- Always `save_checkpoint` after manual UDIM tile organization.

## Validation checklist
- `unwrap_uvs` generated clean islands with `zero_area_uv_faces: 0`.
- User placed islands into integer `[k, k+1]` UDIM bounds without crossing tile borders (`U = 1.0, 2.0, ...`).
- Post-arrangement `audit_uvs` shows `uv_bounds` matching expected tile count and consistent `texel_density_max_min_ratio`.

## Example request
"Help me set up a 3-tile UDIM layout (`1001` chassis, `1002` wheels, `1003` interior) on `Rover_Hero`, starting with an initial unwrap and checking bounds afterward."

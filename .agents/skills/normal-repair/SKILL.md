---
name: normal-repair
description: Fix inverted or inconsistent face normals on mesh objects and distinguish face-winding repair from smooth/flat shading or custom normal workflows.
---

## When to use
Use this skill when a mesh appears inside-out in game engines (backface culling), shades dark/black along seams, produces inverted `SOLIDIFY`/`BOOLEAN` results, or shows normal seams after mirroring/extrusion.

## Required inputs
- Target `MESH` object name(s).
- Expected normal direction (`outside` for standard solids, `inside` only for inverted-hull outlines or interior room shells).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect target object(s) via `scenesmith.inspect_object` (`scale`, `modifiers`, `mesh_stats`).
2. Run `scenesmith.audit_mesh` first:
   - Non-manifold edges (`non_manifold_edges > 0`, such as T-junctions or internal faces) make "outside" mathematically ambiguous so `recalculate_normals` may still flip pockets until manifold faults are fixed.
   - Check `scale`: negative scale (`scale[i] < 0`, e.g., `[-1, 1, 1]`) inverts normals in world/export space even if local face winding looks valid! Flag negative scale for manual `Ctrl+A -> Apply Scale` followed by `recalculate_normals`.
3. Recalculate face winding using `scenesmith.recalculate_normals`:
   - `inside: false` for standard outward-facing solids.
   - `inside: true` only when intentionally building inward-facing rooms or backface-culled outlines.
4. Re-check `scenesmith.audit_mesh` (if `non_manifold_edges > 0` or `loose_vertices > 0`, pair with `scenesmith.merge_vertices` dry-run -> confirm, then run `recalculate_normals` again).
5. Clarify v1 boundaries honestly:
   - Enabling `Face Orientation` overlay in the 3D Viewport, toggling Smooth/Flat shading, marking Sharp edges, and transferring/clearing Custom Split Normals are `not_supported` via v1 typed tools; guide the user to check `Viewport Overlays -> Face Orientation` (blue = outside, red = inside) in Blender UI.
   - For flat-surface gradient issues rather than inverted faces, pair with `WEIGHTED_NORMAL` (`add_modifier`).

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — detect negative `scale` and modifier stack interactions.
- `scenesmith.audit_mesh` — detect non-manifold edges that block clean normal recalculation.
- `scenesmith.merge_vertices` — weld split seams if disconnected shells invert independently.
- `scenesmith.recalculate_normals` — recalculate all face normals `outside` or `inside`.
- `scenesmith.add_modifier` — optionally add `WEIGHTED_NORMAL` for hard-surface shading polish.

## Safety and rollback
- `recalculate_normals` pushes a Blender undo step (`undo_available: true`), and `save_checkpoint` is recommended before batch-fixing many assets.
- Failure mode: running `recalculate_normals` on an object with negative scale (`[-1, 1, 1]`) without applying scale in Blender UI leaves exported normals inverted in `GLB`/`FBX`.

## Validation checklist
- Object `scale` components are all positive (`> 0`).
- `audit_mesh` confirms `non_manifold_edges: 0` (or remaining manifold ambiguities are reported).
- `recalculate_normals` reports `faces_processed > 0` with expected `direction` (`outside` or `inside`).

## Example request
"My exported `Wall_Arch` looks inside-out in Godot—check for negative scale or non-manifold edges and recalculate its normals outward."

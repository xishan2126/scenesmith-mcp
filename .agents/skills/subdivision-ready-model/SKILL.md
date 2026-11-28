---
name: subdivision-ready-model
description: Audit topology for quad flow, ngons, and non-manifold faults, then configure Subdivision Surface modifiers for smooth high-poly rendering.
---

## When to use
Use this skill when preparing an organic asset, automotive panel, or smooth hero prop for Catmull-Clark Subdivision Surface smoothing (`SUBSURF`) and verifying mesh cleanliness beforehand.

## Required inputs
- Target `MESH` object name.
- Target viewport/render subdivision levels (`levels` `0..4`, `render_levels` `0..5`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect `scenesmith.inspect_object` (`scale`, existing `modifiers`, `mesh_stats`).
2. Run `scenesmith.audit_mesh` to evaluate SubD readiness:
   - Check `ngons`, `tris`, `non_manifold_edges`, `loose_vertices`, `loose_edges`, `degenerate_faces`, and `watertight`.
   - Flag any `non_manifold_edges > 0` or `ngons > 0`, because poles/ngons pinch under Catmull-Clark smoothing.
3. Run automated pre-SubD fixes where needed:
   - `scenesmith.merge_vertices` (dry-run -> `confirm_token`, `distance: 0.0001`) if unmerged seams split the surface during subdivision.
   - `scenesmith.recalculate_normals` (`inside: false`) to prevent creased shading seams across flipped faces.
4. Add or update the `SUBSURF` modifier via `scenesmith.add_modifier` (`modifier_type: "SUBSURF"`) or `scenesmith.configure_modifier`:
   - Set `levels: 1–2` for responsive viewport editing (max `4`) and `render_levels: 2–3` (max `5`).
5. Note limitation: adding holding/support loops (`Ctrl+R`), edge creasing (`Shift+E`), and quad-retopology of ngons are interactive Edit Mode operations (`not_supported` in v1 tools). Clearly list any `ngons` count from `audit_mesh` and guide the user to insert support loops or resolve ngons to quads in Edit Mode, then return to Object Mode for re-audit.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — check existing modifier order (e.g., `MIRROR` before `SUBSURF`) and scale.
- `scenesmith.audit_mesh` — quantify `quads`, `tris`, `ngons`, `non_manifold_edges`, and `loose_vertices`.
- `scenesmith.merge_vertices` — dry-run and weld split vertices before smoothing.
- `scenesmith.recalculate_normals` — ensure uniform outward normals.
- `scenesmith.add_modifier` / `scenesmith.configure_modifier` — configure `SUBSURF` (`levels` `0..4`, `render_levels` `0..5`).

## Safety and rollback
- Keep `SUBSURF` unapplied while modeling; never exceed `levels: 2` on dense base meshes without checking polygon count (`vertices * 4^levels` growth).
- Failure mode: placing `SUBSURF` above `MIRROR` rounds the center seam instead of bridging it; verify modifier order via `inspect_object` and warn the user to reorder in Blender UI if needed.

## Validation checklist
- `audit_mesh` reports `non_manifold_edges: 0` and `loose_vertices: 0` (and flags any remaining `ngons` for manual Edit Mode cleanup).
- `SUBSURF` has `levels` (`0..4`) and `render_levels` (`0..5`) set within viewport budget.
- Normals are unified outward.

## Example request
"Audit `Car_Fender` for SubD readiness, weld any split seam vertices, and add a Subdivision Surface modifier at viewport level 1 / render level 3."

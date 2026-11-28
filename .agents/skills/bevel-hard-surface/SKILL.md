---
name: bevel-hard-surface
description: Add and tune clean non-destructive Bevel modifiers on hard-surface meshes for crisp specular highlights without pinching or overlapping geometry.
---

## When to use
Use this skill when finishing hard-surface props, machinery, architectural trim, or beveled furniture edges so edges catch light realistically before shading, weighted normals, or game export.

## Required inputs
- Target `MESH` object name.
- Desired bevel profile (`width` in meters, `segments`, and `limit_method`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the target mesh via `scenesmith.inspect_object` and `scenesmith.audit_mesh`.
2. Check two critical prerequisites before beveling:
   - **Unit scale:** If `inspect_object.scale` is not `[1.0, 1.0, 1.0]`, non-uniform scale distorts bevel widths; advise the user to run `Ctrl+A -> Apply Scale` in Blender UI first (`not_supported` in v1).
   - **Clean topology:** If `audit_mesh` shows duplicate vertices (`loose_vertices` or overlapping seams), preview and run `scenesmith.merge_vertices` (`distance: 0.0001`) and `scenesmith.recalculate_normals`.
3. Add a `BEVEL` modifier using `scenesmith.add_modifier` (`modifier_type: "BEVEL"`, `modifier_name: "SM_Bevel"`):
   - Game-ready chamfer: `width: 0.003–0.015`, `segments: 1` (single chamfer) or `2` (for curved highlights).
   - Hero / SubD / high-poly render: `width: 0.002–0.01`, `segments: 2–4`.
   - `limit_method: "ANGLE"` with `angle_limit_deg: 30.0` (range `0.0–180.0`) so flat coplanar seams are skipped. Use `"WEIGHT"` only if the user already painted bevel edge weights manually in Edit Mode.
4. Tune iteratively with `scenesmith.configure_modifier` if corners pinch or overshoot (`width` clamped to `0.0–10.0`, `segments` `1–16`).
5. Note limitation: `harden_normals`, `clamp_overlap`, and `miter_outer` are not in the v1 `BEVEL` allowlist; if edges still overlap or need custom miters, guide the user to toggle `Clamp Overlap` in Blender's Modifier Properties, or pair with `WEIGHTED_NORMAL` via `add_modifier`.
6. Leave non-destructive during lookdev, or apply via `scenesmith.apply_modifier` (dry-run -> `confirm_token`) only after final approval.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — check `scale`, `dimensions`, and existing modifier stack order.
- `scenesmith.audit_mesh` — verify manifold/clean geometry before beveling.
- `scenesmith.merge_vertices` / `scenesmith.recalculate_normals` — fix duplicate vertices and inverted faces.
- `scenesmith.add_modifier` / `scenesmith.configure_modifier` — add and tune `BEVEL` (`width`, `segments`, `angle_limit_deg`, `limit_method`).
- `scenesmith.apply_modifier` — commit bevel after dry-run preview when baking geometry.

## Safety and rollback
- Keep `BEVEL` non-destructive while iterating; `apply_modifier` increases vertex/polygon counts significantly and requires dry-run + `confirm_token`.
- Failure mode: adding `BEVEL` before `MIRROR` can bevel the symmetry seam; check `inspect_object.modifiers` order and advise reordering in Blender UI if `MIRROR` sits below `BEVEL`.

## Validation checklist
- Target object has `[1.0, 1.0, 1.0]` scale or user was alerted before beveling.
- `BEVEL` parameters fall within safe bounds (`width`, `segments`, `angle_limit_deg`, `limit_method`).
- Post-bevel `audit_mesh` (if applied) shows zero degenerate faces or non-manifold edges.

## Example request
"Add a clean 5mm, 2-segment angle-limited bevel to `Receiver_Housing` so edges catch highlights without beveling flat coplanar edges."

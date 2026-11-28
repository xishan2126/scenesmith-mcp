---
name: mirror-symmetry
description: Set up and verify non-destructive Mirror modifiers with axis clipping and merge thresholds for symmetrical modeling and clean center seams.
---

## When to use
Use this skill when modeling bilaterally or radially symmetrical objects (characters, vehicles, weapons, furniture, architectural arches) or diagnosing center-seam gaps, overlapping center faces, or inverted UV/normal seams across a mirror plane.

## Required inputs
- Target `MESH` object name.
- Mirror axis flags (`use_axis_x`, `use_axis_y`, `use_axis_z`), `use_clip`, and `merge_threshold` (`0.0..0.1`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the object via `scenesmith.inspect_object` (`location`, `rotation_euler_deg`, `scale`, `modifiers`).
2. Check origin alignment before mirroring: `MIRROR` reflects around the object's origin in local space. If the object is offset off-axis (`location` unintended) or rotated, adjust with `scenesmith.transform_object`, or note that moving the object's origin (`Object -> Set Origin`) and bisecting/deleting half of an already-symmetrical mesh are manual Blender UI steps (`not_supported` in v1).
3. Add or update the `MIRROR` modifier using `scenesmith.add_modifier` (`modifier_type: "MIRROR"`) or `scenesmith.configure_modifier`:
   - Set `use_axis_x: true` (for left-right `+X/-X` symmetry in Blender's `+Y` forward space), `use_axis_y: false`, `use_axis_z: false` (or multi-axis as needed).
   - Enable `use_clip: true` so center vertices lock to the mirror plane during Edit Mode work.
   - Set `merge_threshold: 0.001` (range `0.0–0.1` meters) to weld center-line vertices cleanly without collapsing nearby narrow details.
4. Check stack order via `inspect_object`: `MIRROR` should normally sit **above** `BEVEL`, `SUBSURF`, and `WEIGHTED_NORMAL`.
5. Note limitation: `use_bisect_axis`, `mirror_object`, and UV mirror offsets (`use_mirror_u`) are not in the v1 `MIRROR` allowlist; instruct the user if a custom mirror-empty target or U-tile flip for symmetrical UV baking is needed in Blender's Modifier Properties.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — verify object origin/transform, scale, and modifier stack order.
- `scenesmith.transform_object` — align object position/rotation if needed.
- `scenesmith.add_modifier` / `scenesmith.configure_modifier` — configure `MIRROR` (`use_axis_x`, `use_axis_y`, `use_axis_z`, `use_clip`, `merge_threshold`).
- `scenesmith.apply_modifier` — dry-run and apply mirror only when ready for asymmetric edits or final export bake.
- `scenesmith.audit_mesh` — verify zero non-manifold center-seam artifacts after applying.

## Safety and rollback
- Keep `MIRROR` live while modeling; save a checkpoint (`scenesmith.save_checkpoint`) before `apply_modifier` (requires dry-run + `confirm_token`).
- Failure mode: setting `merge_threshold` too large (`> 0.01`) collapses small details near the centerline into welded spikes; keep `0.0005–0.002` for meter-scale props.

## Validation checklist
- Correct axis (`X`/`Y`/`Z`) enabled with `use_clip: true` and conservative `merge_threshold` (`0.0005–0.005`).
- `MIRROR` sits before `BEVEL`/`SUBSURF` in the modifier stack.
- Center seam shows no gaps or overlapping double-faces.

## Example request
"Add an X-axis Mirror modifier with clipping enabled and a 1mm merge threshold to `Drone_Wing`."

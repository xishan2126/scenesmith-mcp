---
name: weighted-normal-finish
description: Apply non-destructive Bevel and Weighted Normal modifiers to eliminate shading gradients on flat-chamfered hard-surface game assets.
---

## When to use
Use this skill as the final shading-polish pass on low/mid-poly hard-surface assets (weapons, vehicles, sci-fi panels, machinery) where large flat faces adjacent to chamfered bevels show ugly smooth-shading gradients.

## Required inputs
- Target `MESH` object name.
- Desired bevel chamfer width/segments and `WEIGHTED_NORMAL` parameters (`keep_sharp`, `weight` `1..100`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the target via `scenesmith.inspect_object` (`modifiers`, `scale`) and `scenesmith.audit_mesh`.
2. Ensure clean geometry before weighting face normals:
   - Run `scenesmith.recalculate_normals` (`inside: false`) so all face directions point outward consistently.
   - Check `scale == [1.0, 1.0, 1.0]`; if non-uniform, advise manual `Ctrl+A -> Apply Scale` in Blender UI first.
3. Verify or add a `BEVEL` modifier (`scenesmith.add_modifier` / `scenesmith.configure_modifier`) with `segments: 1` (or `2`), `limit_method: "ANGLE"`, `angle_limit_deg: 30.0`, and `width: 0.002–0.015`.
4. Add `WEIGHTED_NORMAL` **after** `BEVEL` using `scenesmith.add_modifier`:
   - `modifier_type: "WEIGHTED_NORMAL"`
   - `params: {"keep_sharp": true, "weight": 50}` (range `1..100`; increase toward `75–100` to bias shading more strongly toward larger flat polygons).
5. Note two Blender UI steps that are `not_supported` via v1 typed tools:
   - Enabling Smooth Shading (`Object -> Shade Smooth` or `Shade Auto Smooth` modifier) on polygon faces.
   - Marking specific hard edges as Sharp (`Ctrl+E -> Mark Sharp`) in Edit Mode.
   Instruct the user to enable Smooth Shading in Blender's viewport and verify the specular reflections cleanly snap to the flat faces.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — verify modifier stack order (`BEVEL` before `WEIGHTED_NORMAL`) and object scale.
- `scenesmith.audit_mesh` — confirm no degenerate faces or non-manifold edges distort face-area weights.
- `scenesmith.recalculate_normals` — align outward face normals prior to weighting.
- `scenesmith.add_modifier` / `scenesmith.configure_modifier` — configure `BEVEL` and `WEIGHTED_NORMAL` (`keep_sharp`, `weight` `1..100`).

## Safety and rollback
- Keep `WEIGHTED_NORMAL` unapplied during lookdev; if exporting to game engines (`FBX`/`GLB`), `scenesmith.export_asset` (`apply_modifiers: true`) bakes the custom normals cleanly on export, or use `TRIANGULATE` with `keep_custom_normals: true` (`add_modifier`).
- Failure mode: `WEIGHTED_NORMAL` has no visible effect if faces are set to Flat Shading; always remind the user to enable Smooth Shading in Blender.

## Validation checklist
- `BEVEL` precedes `WEIGHTED_NORMAL` in `inspect_object.modifiers`.
- `recalculate_normals` succeeded and `audit_mesh` reports `degenerate_faces: 0`.
- `weight` is within `1..100` and `keep_sharp` matches the asset's hard-edge strategy.

## Example request
"Finish `SciFi_Crate` with a 4mm single-segment bevel and a Weighted Normal modifier (`weight: 70`, `keep_sharp: true`) so the flat panels shade cleanly."

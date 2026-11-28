---
name: composition-audit
description: "Audit active camera framing, subject margins, clip planes, lens distortion, lighting obstructions, and render aspect ratio before final output."
---

## When to use
Use this skill before final rendering when you need a quantitative and visual check that the active camera frames the subject cleanly with zero clipped edges, obstructed sightlines, or mismatched aspect settings.

## Required inputs
- Active or target camera name and primary subject object(s) to evaluate.
- Intended framing standard (e.g., rule-of-thirds, centered hero with `15%–25%` margins, `16:9` / `4:5` / `1:1` aspect ratio).

## Workflow
1. Run `scenesmith.ping` and `scenesmith.get_scene_summary` to confirm the active camera, render resolution, percentage scale, and scene warnings.
2. Read `scenesmith://scene/render-settings` (or inspect via `scenesmith.get_render_status`) to check resolution (`X x Y`), pixel aspect, and color management.
3. Inspect the active camera and hero subject via `scenesmith.inspect_object` to verify lens focal length, clip start/end, world transform, and subject bounding box.
4. Scan for sightline blockers (lights, studio backdrops, hidden/unhidden helper meshes) using `scenesmith.list_objects` and `scenesmith.inspect_collections`—confirm viewport-hidden helpers aren't left render-enabled.
5. Run `scenesmith.validate_scene` (`RENDER_READY`) to catch missing active camera, disabled render layers, or invalid output paths.
6. If adjustments are needed, update camera placement (`scenesmith.transform_object`) or aspect ratio (`scenesmith.configure_render`). Note: Blender's viewport composition guides (`Thirds`, `Golden Ratio`, `Center`) are visual overlays toggled manually in Blender Camera Data -> Viewport Display (`not_supported` via typed tools). Finish with a low-sample `scenesmith.render_scene` preview (dry-run + `confirm_token`) and verify via `scenesmith.get_render_status`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Scene & render audit | `scenesmith.get_scene_summary`, `scenesmith.get_render_status` | Verify active camera and output dimensions |
| Sightline & visibility | `scenesmith.inspect_object`, `scenesmith.list_objects`, `scenesmith.inspect_collections` | Spot render-enabled blockers or clipped bounds |
| Preflight check | `scenesmith.validate_scene` | Run `RENDER_READY` validation suite |
| Fix & preview | `scenesmith.transform_object`, `scenesmith.configure_render`, `scenesmith.render_scene` | Adjust framing and inspect preview output |

## Safety and rollback
- Save a checkpoint with `scenesmith.save_checkpoint` before moving an approved camera or deleting obstructing helper objects.
- Use `scenesmith.delete_objects` only after reviewing the dry-run list and obtaining `confirm_token`.
- **Failure modes:** Helper primitives hidden in viewport (`hide_viewport=True`) still active in final render (`hide_render=False`), focal length `< 28 mm` exaggerating foreground nose/bevel distortion, or `clip_end` cutting off distant horizon geometry.

## Validation checklist
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) passes with active camera confirmed.
- [ ] Subject bounding box fits within camera frustum and clip planes with safe margins.
- [ ] No light emitters or viewport-hidden helpers block the camera sightline in renders.
- [ ] Preview render via `scenesmith.render_scene` confirms clean silhouette and balanced negative space.

## Example request
"Audit `Cam_Hero` framing on `Backpack_Asset` for 1920x1080 output and verify nothing in `Studio_Helpers` blocks the shot."

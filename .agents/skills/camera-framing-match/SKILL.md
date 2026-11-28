---
name: camera-framing-match
description: "Create or adjust a SceneSmith camera with exact focal length, clip bounds, and Track To targeting to frame a hero subject cleanly."
---

## When to use
Use this skill when framing a product, character, or architectural shot to match a specific composition, lens focal length, or reference camera angle without clipping geometry.

## Required inputs
- Target subject object name(s) and framing style (tight macro, medium hero 70% frame fill, or wide environmental establishing shot).
- Desired focal length (`24–35 mm` wide, `50 mm` standard, `85–135 mm` telephoto compression) and output aspect ratio (e.g., `1920x1080`, `1080x1350`).
- Optional camera position/offset and whether a `Track To` target should lock aim onto the subject.

## Workflow
1. Run `scenesmith.ping` and `scenesmith.get_scene_summary` to inspect active cameras, units, and current render resolution.
2. Inspect the subject's world location and bounding dimensions via `scenesmith.inspect_object` (or `scenesmith.list_objects` across a target collection) to compute the bounding center and radius.
3. Choose focal length and camera distance: for a `50–85 mm` hero shot, place the camera roughly `2.5–4.5x` the subject's largest visible dimension away, elevated `10°–25°` above horizon for readable three-quarter depth.
4. Create the camera via `scenesmith.create_camera` with validated focal length, `clip_start` (`0.01–0.1 m` for tabletop, `0.1–0.5 m` for architecture), `clip_end` (`100–2000 m`), optional `Track To` target, and `set_active=True` (or adjust an existing camera with `scenesmith.transform_object` and `scenesmith.set_active_camera`).
5. Verify aspect ratio and resolution in `scenesmith.configure_render` because changing aspect ratio alters horizontal/vertical crop framing.
6. Run a fast preview render (`25%–50%` resolution) via `scenesmith.render_scene` after approval and inspect framing via `scenesmith.get_render_status`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Bounds & aspect check | `scenesmith.get_scene_summary`, `scenesmith.inspect_object` | Calculate subject center and framing span |
| Camera setup | `scenesmith.create_camera`, `scenesmith.transform_object`, `scenesmith.set_active_camera` | Set lens, clip planes, and `Track To` target |
| Aspect sync | `scenesmith.configure_render` | Lock resolution matching desired aspect ratio |
| Framing verify | `scenesmith.render_scene`, `scenesmith.get_render_status` | Preview crop and margins |

## Safety and rollback
- Keep existing approved cameras intact by creating a named variant (e.g., `Cam_Hero_85mm`) instead of overwriting `Camera`; clean up unused cameras only via `scenesmith.delete_objects` dry-run + `confirm_token`.
- Save a checkpoint with `scenesmith.save_checkpoint` before altering an animated or locked production camera.
- **Failure modes:** `clip_start` too large (`> 0.5 m`) slicing foreground product details, `clip_start` too small (`< 0.001 m`) with huge `clip_end` causing Z-fighting, or `Track To` aimed at an off-center object origin instead of visual center.

## Validation checklist
- [ ] Active camera is explicitly set via `scenesmith.set_active_camera` or `create_camera`.
- [ ] Subject sits inside `clip_start` and `clip_end` bounds with zero near-plane clipping.
- [ ] Output resolution and aspect ratio are confirmed via `scenesmith.configure_render`.
- [ ] Preview render confirms balanced headroom/margins and undistorted perspective.

## Example request
"Frame `Ceramic_Vase` as a vertical 4:5 hero shot (1080x1350) using an 85 mm lens aimed cleanly at the vase center."

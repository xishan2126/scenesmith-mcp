---
name: object-keyframe-animation
description: "Set frame rate, timeline bounds, and object location, rotation, and scale keyframes with validated interpolation using SceneSmith."
---

## When to use
Use this skill when animating rigid objects—doors, drawers, pistons, floating props, or turntable subjects—across explicit start/end frames with clean keyframe channels.

## Required inputs
- Target object name(s) and channels to animate (`location`, `rotation_euler`, `scale`).
- Frame rate (`24`, `30`, or `60` fps), timeline start/end frames, and key pose list `(frame, transform values, interpolation)`.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities` (check supported `set_keyframes` channels and interpolation modes), and `scenesmith.get_scene_summary`.
2. Inspect the target object's starting transform, rotation mode, and parent/collection context via `scenesmith.inspect_object`. Verify rest-pose coordinates before inserting keyframes so the object doesn't snap unexpectedly.
3. Configure the timeline using `scenesmith.set_frame_range` (`frame_start`, `frame_end`, `frame_step=1`, `fps`).
4. Insert keyframes sequentially using `scenesmith.set_keyframes` for each pose frame, specifying only the channels that actually change (`location`, `rotation_euler`, or `scale`) and the desired interpolation (`BEZIER`, `LINEAR`, or `CONSTANT`). Avoid keying unchanged channels unless locking a hold pose.
5. For stepped holds (e.g., mechanical pause from frame `20` to `35`), insert identical keyframe values at both `20` and `35`—otherwise `BEZIER` overshoot causes unwanted drift ("floaty hold") between identical keys.
6. Verify timing and silhouette at key frames by rendering still previews at start, mid, and end frames via `scenesmith.configure_render` + `scenesmith.render_scene` (dry-run + `confirm_token`) if visual check is needed, and inspect via `scenesmith.get_render_status`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Rest pose & limits | `scenesmith.get_capabilities`, `scenesmith.inspect_object` | Confirm channels, bounds, and start transforms |
| Timeline bounds | `scenesmith.set_frame_range` | Set `frame_start`, `frame_end`, `frame_step`, `fps` |
| Keyframe insertion | `scenesmith.set_keyframes` | Key `location`, `rotation_euler`, `scale` + interpolation |
| Pose verification | `scenesmith.render_scene`, `scenesmith.get_render_status` | Optional still check at key frames |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before overwriting or re-timing existing keyframed objects.
- Keep `scale` positive (`> 0.001`) when animating pop-in/out; keying `scale = 0` creates singular matrices that break normals and physics.
- **Failure modes:** Keying Euler rotations past `180°` in shortest-path expectations or mixing rotation axes causing gimbal wobble, floating holds between identical Bezier keys, or forgetting `set_frame_range` leaving `frame_end` at default `250`.

## Validation checklist
- [ ] `scenesmith.set_frame_range` matches target duration and FPS (`24`, `30`, or `60`).
- [ ] Only required transform channels are keyed at each beat, with explicit hold keys where pauses occur.
- [ ] `scenesmith.inspect_object` confirms expected rest/keyed transform state without zeroed scale.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint` after keyframing.

## Example request
"Animate `Drawer_Top` sliding out along -Y by 0.35 m from frame 1 to 24 at 30 fps, holding until frame 40, and closing by frame 64."

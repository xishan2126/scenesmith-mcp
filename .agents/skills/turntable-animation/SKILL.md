---
name: turntable-animation
description: "Key seamless 360-degree turntable rotation on a hero asset with linear interpolation, frame-end+1 loop math, and multi-angle render checks."
---

## When to use
Use this skill when animating a 360-degree product or character turntable showcase ready for video rendering or interactive frame-sequence inspection.

## Required inputs
- Hero object (or parent root object) name to rotate around `Z`.
- Duration and frame rate (e.g., `120` frames at `24 fps` = 5s, or `180` frames at `30 fps` = 6s), plus rotation direction (clockwise `-360°` or counter-clockwise `+360°`).
- Optional active camera name (or pair with `turntable-camera-rig` first).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to check active camera, FPS, and units.
2. Inspect the hero object via `scenesmith.inspect_object` to confirm:
   - Its origin sits cleanly at its visual center `(cx, cy)`—an off-center pivot makes the asset swing off-screen during rotation!
   - If the asset is composed of multiple unparented parts, note that SceneSmith v0.1.0 does not create `Empty` parent hierarchies directly (`not_supported`); instruct the user to parent all parts to a centered `Turntable_Root` Empty in Blender UI first, or rotate a single combined object.
3. Set the timeline via `scenesmith.set_frame_range` (e.g., `frame_start=1`, `frame_end=120`, `fps=24`).
4. Key `rotation_euler` on the hero/root via `scenesmith.set_keyframes`:
   - `frame 1`: initial `(rx, ry, rz)` with `LINEAR` interpolation.
   - `frame_end + 1` (`121`): `(rx, ry, rz + 360.0)` (or `-360.0`) with `LINEAR` interpolation so `frame 1` and `frame 120` never repeat the identical `0°` frame.
5. Run `scenesmith.validate_scene` (`RENDER_READY`) and save a checkpoint via `scenesmith.save_checkpoint`.
6. Note that `scenesmith.render_scene` renders individual still frames (`not_supported` for batch animation output); guide the user to verify `frame 1`, `frame 31` (`90°`), and `frame 61` (`180°`) via `scenesmith.render_scene` or render the full sequence (`Ctrl+F12`) in Blender UI.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Pivot & parts check | `scenesmith.inspect_object`, `scenesmith.list_objects` | Verify centered origin and single/parented root |
| Timeline setup | `scenesmith.set_frame_range` | Set `1..N` frames and `24/30/60` fps |
| 360° rotation keys | `scenesmith.set_keyframes` | `LINEAR` interpolation from `frame 1` to `N+1` |
| Multi-part parenting / full clip | Manual in Blender UI (`not_supported`) | Parent multi-mesh rigs or run `Ctrl+F12` animation |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before keying transforms on multi-part assets.
- Never key identical rotation on `10` separate unparented sub-objects unless all share the exact same world pivot—they will spin around their own local centers and drift apart!
- **Failure modes:** `BEZIER` ease-in/out causing turntable speed to stall every revolution, `360°` placed on `frame_end` instead of `frame_end + 1`, or lights rotating with the object if mistakenly parented.

## Validation checklist
- [ ] Rotating target has a centered pivot (or confirmed single parent root).
- [ ] `LINEAR` keyframes span `frame_start` (`0°`) to `frame_end + 1` (`±360°`).
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) passes with active camera and lighting in place.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint`.

## Example request
"Set up a 6-second, 30 fps clockwise turntable animation on `Sneaker_Root` from frame 1 to 180."

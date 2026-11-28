---
name: turntable-camera-rig
description: "Build a centered orbit camera and pivot setup for 360-degree asset inspection renders without distorting subject proportions."
---

## When to use
Use this skill when setting up a 360-degree showcase camera rig around a character, prop, or product for portfolio look-dev or QA review.

## Required inputs
- Hero subject object or collection name and exact bounding center.
- Camera elevation (`5°–20°`), focal length (`50–85 mm`), and frame fill target (`65%–80%`).
- Optional frame count (`72–240` frames) if preparing for rotation animation.

## Workflow
1. Run `scenesmith.ping` and `scenesmith.get_scene_summary` to confirm scene units and current frame range.
2. Inspect the subject via `scenesmith.inspect_object` (or `scenesmith.list_objects`) to locate its true world center `(cx, cy, cz)` and bounding radius `R`.
3. Create a central pivot empty or marker proxy if needed, or compute orbit radius `D = R * 3.0–4.0` for a `50–85 mm` lens so the entire silhouette clears margins at every angle (especially diagonal corners of wide objects!).
4. Create the turntable camera via `scenesmith.create_camera` at `(cx, cy - D, cz + D * tan(elevation))` with `Track To` targeting the subject center and `set_active=True`.
5. Note on rig parenting (`not_supported` directly via v1 tools): SceneSmith v0.1.0 does not create `Empty` pivot objects with parent-child constraints automatically. If orbiting the camera via a single parent empty is preferred over rotating the subject or keyframing camera positions, instruct the user to add an `Empty` at `(cx, cy, cz)` and parent the camera (`Ctrl+P`) in Blender UI—or pair with `turntable-animation` to keyframe subject `Z` rotation (`0° -> 360°`) cleanly via `scenesmith.set_keyframes`.
6. Organize the camera and lights into a `Turntable_Rig` collection via `scenesmith.organize_collections` (dry-run + `confirm_token`), verify framing at `0°` and `90°` via `scenesmith.render_scene`, and inspect output with `scenesmith.get_render_status`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Bounds inspection | `scenesmith.inspect_object`, `scenesmith.get_scene_summary` | Measure max diagonal radius `R` |
| Camera & tracking | `scenesmith.create_camera`, `scenesmith.set_active_camera` | `50–85 mm` lens + `Track To` target |
| Pivot parenting | Manual in Blender UI (`not_supported`) | Or rotate subject via `scenesmith.set_keyframes` |
| Collection & test | `scenesmith.organize_collections`, `scenesmith.render_scene`, `scenesmith.get_render_status` | Test 0° and 90° silhouettes before full render |

## Safety and rollback
- Save a checkpoint with `scenesmith.save_checkpoint` before rotating any rigged or multi-part asset.
- Never keyframe rotation on individual child parts separately—verify pivot alignment first so parts don't orbit apart.
- **Failure modes:** Framing calibrated only on the narrow front view causing wide side wings to crop at `90°`, off-center object origin causing wobble, or stationary harsh spotlight creating blown-out hotspots as the object turns.

## Validation checklist
- [ ] Orbit radius accommodates the widest diagonal bounding dimension with `15%+` margin.
- [ ] Camera `Track To` aims at the subject's visual center, not a corner origin.
- [ ] Lights are balanced enough to illuminate all `360°` angles without pitch-black backfaces.
- [ ] Preview renders at `0°` and `90°` verified via `scenesmith.get_render_status` show zero cropping.

## Example request
"Create a 65 mm turntable camera rig centered on `SciFi_Helmet` at 15 degrees elevation and verify both front and side framing."

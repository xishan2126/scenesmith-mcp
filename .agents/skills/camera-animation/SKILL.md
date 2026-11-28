---
name: camera-animation
description: "Animate smooth dolly, crane, pan, or push-in camera moves using SceneSmith camera tracking, frame bounds, and location/rotation keyframes."
---

## When to use
Use this skill when creating cinematic camera sweeps—push-ins, lateral slider trucks, reveal cranes, or architectural fly-through keyframes—with stable focal targeting.

## Required inputs
- Camera name (or lens spec `24–85 mm` to create one) and optional `Track To` target object name.
- Start/end camera coordinates, frame rate (`24` or `30` fps), and duration in frames.
- Motion curve style (`BEZIER` ease-in-out for cinema reveals, `LINEAR` for steady architectural flythroughs).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to inspect timeline defaults and render resolution.
2. Inspect the scene bounds and target object via `scenesmith.inspect_object` so the camera path stays clear of walls, props, and light planes.
3. Create (or verify) the camera via `scenesmith.create_camera` with `Track To` targeting the focal subject if aim lock is desired, and activate it via `scenesmith.set_active_camera`. Note: When `Track To` is active, keyframe only `location`—keying `rotation_euler` while `Track To` overrides orientation causes conflicting channels!
4. Configure timeline bounds via `scenesmith.set_frame_range` (`frame_start`, `frame_end`, `fps`).
5. Insert keyframe beats via `scenesmith.set_keyframes` (`location`, and `rotation_euler` only if no `Track To` constraint is active) at start, optional mid-arc waypoint (for curved push-ins instead of straight lines), and end frames.
6. **Manual Path / Lens Animation (`not_supported` in v0.1.0):** Curve `Follow Path` constraints, animated focal length/DOF focus pulls, and Graph Editor handle smoothing are manual in Blender UI. Guide the user if rack focus or spline-rail paths are needed.
7. Save a checkpoint via `scenesmith.save_checkpoint` and optionally preview start/end keyframes with `scenesmith.render_scene` (dry-run + `confirm_token`).

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Sightline & bounds | `scenesmith.inspect_object`, `scenesmith.get_scene_summary` | Check path clearance |
| Camera & aim lock | `scenesmith.create_camera`, `scenesmith.set_active_camera` | Optional `Track To` target |
| Timeline & path keys | `scenesmith.set_frame_range`, `scenesmith.set_keyframes` | Key `location` (and `rotation_euler` if untracked) |
| Follow Path / rack focus | Manual in Blender UI (`not_supported`) | Spline rail constraint or focal-length keys |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before keyframing an existing hero camera—or duplicate/create a dedicated `Cam_Shot_01` first.
- Keep camera movement smooth (`< 1–3 m/s` on architectural interiors) to prevent motion-blur smearing or jarring cuts.
- **Failure modes:** Keying `rotation_euler` on a `Track To` camera (ignored or fighting constraint), straight 2-keyframe dolly clipping through a corner pillar (needs a mid-frame waypoint), or `clip_start` intersecting foreground props mid-move.

## Validation checklist
- [ ] Active camera is set via `scenesmith.set_active_camera` and clears all scene obstructions along its path.
- [ ] `Track To` cameras only key `location` (no redundant/conflicting rotation keys).
- [ ] `scenesmith.set_frame_range` matches shot duration and FPS (`24`/`30`).
- [ ] Checkpoint saved via `scenesmith.save_checkpoint` and key poses previewed cleanly.

## Example request
"Create a 35 mm tracked camera `Cam_Reveal` that dollies 3 meters closer and rises 0.8 meters toward `Sculpture_Bust` over frames 1–96 at 24 fps."

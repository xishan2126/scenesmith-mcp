---
name: orthographic-layout
description: "Set up distortion-free orthographic cameras for architectural elevations, CAD blueprints, game sprites, or isometric dioramas."
---

## When to use
Use this skill when producing front/side/top technical elevations, 2.5D isometric game views, or scale-accurate asset sheets where perspective convergence must be eliminated.

## Required inputs
- Target object(s) or scene bounds to cover.
- Projection style: cardinal elevation (`Front`, `Right`, `Top`) or true isometric (`~54.736°` X tilt, `45°` Z rotation, or `60°` game dimetric).
- Desired orthographic scale (world width visible in frame, meters) and output resolution.

## Workflow
1. Verify bridge readiness with `scenesmith.ping` and `scenesmith.get_capabilities` (check camera projection options supported by `scenesmith.create_camera`).
2. Inspect target dimensions and bounding extents using `scenesmith.inspect_object` and `scenesmith.get_scene_summary`.
3. Calculate framing width: set orthographic scale to `1.15–1.35x` the largest projected span (`max(width, height * aspect)`) so margins remain uniform.
4. Create the camera via `scenesmith.create_camera` (passing orthographic mode/scale if exposed by `get_capabilities`; if orthographic projection toggle or `ortho_scale` is not exposed by the typed camera schema, create and position the camera cleanly, note `not_supported` for that specific lens property, and guide the user to switch `Lens -> Type: Orthographic` and set `Orthographic Scale` in Blender's Camera Properties).
5. Position the camera along an exact cardinal or isometric axis via `scenesmith.transform_object` (`90°, 0°, 0°` for Front `-Y`; `90°, 0°, 90°` for Right `+X`; `0°, 0°, 0°` for Top `+Z`; `54.736°, 0°, 45°` for true isometric) and activate it via `scenesmith.set_active_camera`.
6. Sync square or blueprint resolution (`scenesmith.configure_render`), validate with `scenesmith.validate_scene`, and run a low-sample test render (`scenesmith.render_scene` + `confirm_token`).

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Capability & bounds check | `scenesmith.get_capabilities`, `scenesmith.inspect_object` | Check camera schema and target dimensions |
| Camera placement | `scenesmith.create_camera`, `scenesmith.transform_object`, `scenesmith.set_active_camera` | Exact cardinal or isometric Euler angles |
| Unsupported ortho toggle | Manual in Blender UI (`not_supported` if absent in schema) | Toggle `Orthographic` & `Ortho Scale` if needed |
| Output check | `scenesmith.configure_render`, `scenesmith.render_scene`, `scenesmith.get_render_status` | Verify scale margin and clipping |

## Safety and rollback
- Never overwrite an existing perspective hero camera; create separate named orthographic cameras (`Cam_Ortho_Front`, `Cam_Iso_NE`).
- Save a checkpoint with `scenesmith.save_checkpoint` before changing render resolution for blueprint sheets.
- **Failure modes:** Camera positioned inside geometry causing clipped sections (`clip_start` must sit cleanly in front of the bounding box), non-uniform object scale distorting dimensions, or mismatched aspect ratio cropping wide elevations.

## Validation checklist
- [ ] Camera rotation matches exact cardinal (`0°/90°`) or isometric (`54.736°, 0°, 45°`) angles.
- [ ] Camera location clears the subject's full bounding box along the view axis.
- [ ] Orthographic scale includes a `15%–35%` margin around the subject.
- [ ] Render resolution and active camera are verified via `scenesmith.get_render_status`.

## Example request
"Create a true isometric camera rig around `Modular_Tavern_Blockout` at 1024x1024 resolution with clean 20% margins."

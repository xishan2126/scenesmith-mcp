---
name: animation-preview-audit
description: "Verify timeline FPS, frame range, camera framing, and render spot-check frames across key animation beats before final sequence rendering."
---

## When to use
Use this skill before committing hours to a full animation sequence render—verify frame bounds, motion clearance, lighting continuity, and output paths across key timestamps.

## Required inputs
- Active camera name, animated subject(s), and target frame range + FPS.
- Key beat frames to inspect (typically `frame_start`, `25%`, `50%`, `75%`, `frame_end`).
- Preview quality budget (e.g., `EEVEE` or low-sample `CYCLES` at `50%` resolution).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to inspect current FPS, `frame_start`, `frame_end`, active camera, and engine.
2. Confirm exact frame bounds and frame step (`frame_step=1` for final, or larger only for deliberate previews) via `scenesmith.set_frame_range`.
3. Inspect animated objects and cameras via `scenesmith.list_objects` and `scenesmith.inspect_object` to ensure no helper objects are render-enabled and animated subjects haven't drifted off-pivot.
4. Run `scenesmith.validate_scene` (`RENDER_READY`) and check `scenesmith.get_project_dependencies` so external image textures or caches aren't missing mid-shot.
5. Configure fast preview settings (`50%` resolution, `32` samples with denoiser) via `scenesmith.configure_render`. Note: `scenesmith.render_scene` executes single-frame still renders (`not_supported` for batch animation encoding or viewport playblast MP4). To spot-check animation framing across the shot, either render the current critical beat with `scenesmith.render_scene` (dry-run + `confirm_token`) and verify via `scenesmith.get_render_status`, or instruct the user to scrub beats / run `View -> Viewport Render Animation` in Blender UI before launching `Ctrl+F12` full render.
6. Restore final production resolution/percentage via `scenesmith.configure_render` and save a checkpoint via `scenesmith.save_checkpoint`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Timeline & scene check | `scenesmith.get_scene_summary`, `scenesmith.set_frame_range` | Lock exact `frame_start..frame_end` and `fps` |
| Asset & dependency audit | `scenesmith.validate_scene`, `scenesmith.get_project_dependencies` | Catch missing textures/caches before render |
| Preview spot-check | `scenesmith.configure_render`, `scenesmith.render_scene`, `scenesmith.get_render_status` | Fast still preview at `50%` scale |
| Playblast / full sequence | Manual in Blender UI (`not_supported`) | Viewport Playblast or `Ctrl+F12` animation render |

## Safety and rollback
- Always restore `percentage=100` and production sample count after running `50%` preview renders, or save a checkpoint via `scenesmith.save_checkpoint` beforehand.
- Use distinct preview output filenames so production frames aren't overwritten.
- **Failure modes:** Rendering at `24 fps` when keyframes were timed for `60 fps`, `frame_end` accidentally left at `250` on a `90`-frame loop (rendering 160 static frames), or camera clipping the subject halfway through the move.

## Validation checklist
- [ ] `frame_start`, `frame_end`, `frame_step=1`, and `fps` match delivery spec.
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) and `get_project_dependencies` pass cleanly.
- [ ] Preview render via `scenesmith.get_render_status` verifies exposure and framing without clipping.
- [ ] Production render settings restored and checkpoint saved via `scenesmith.save_checkpoint`.

## Example request
"Audit our 120-frame 24 fps turntable shot before final render—verify timeline bounds, dependencies, and run a 50% preview render check."

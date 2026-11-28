---
name: render-engine-configuration
description: Select and configure Blender render engines (BLENDER_EEVEE vs CYCLES), compute availability, and output format baselines based on Blender version and scene needs. Use before preview or final renders.
---

## When to use
Use this skill at the start of lookdev or rendering to switch between `BLENDER_EEVEE` (fast real-time/NPR/preview) and `CYCLES` (path-traced GI/refraction/caustics), and set initial output format/resolution. Do not use for sample tuning (`render-sample-optimization`) or final preflight (`render-readiness-audit`).

## Required inputs
- Target output goal (fast viewport/turntable preview, stylized toon, or photoreal product/archviz) and desired resolution/format (`PNG`, `OPEN_EXR`, `JPEG`).

## Workflow
1. Verify bridge connection and query available render engines for the active Blender version via `scenesmith.ping` and `scenesmith.get_capabilities` (`available_render_engines`). Note: Blender 5.x uses `BLENDER_EEVEE`, whereas Blender 4.2–4.4 used `BLENDER_EEVEE_NEXT`.
2. Inspect current render settings, camera, and world/lights via `scenesmith.get_scene_summary`.
3. Configure the selected engine and base output properties via `scenesmith.configure_render`:
   - `engine`: `"BLENDER_EEVEE"` or `"CYCLES"` (verified against `available_render_engines`).
   - `resolution_x` / `resolution_y` (e.g. `1920x1080` HD, `1080x1080` square, `2048x2048` hero) and `resolution_percentage` (`50%` test, `100%` final).
   - `file_format`: `"PNG"`, `"JPEG"`, or `"OPEN_EXR"`.
4. Note engine-specific manual adjustments (`not_supported` in v0.1.0): for `CYCLES`, verify `Device` (`GPU Compute` / `OptiX` / `CUDA` / `HIP` / `Metal` vs `CPU`) and `Max Bounces` in `Properties -> Render`; for `BLENDER_EEVEE`, verify `Raytracing` and shadow/thickness settings if refractive glass is present.
5. Re-verify current render settings via `scenesmith.get_render_status`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and query `available_render_engines`.
- `scenesmith.get_scene_summary` — inspect active engine, resolution, camera, and lights.
- `scenesmith.configure_render` — apply engine, resolution, percentage, and file format.
- `scenesmith.get_render_status` — confirm applied render settings.

## Safety and rollback
- Never hardcode `BLENDER_EEVEE_NEXT` blindly on Blender 5.x; always check `available_render_engines` from `get_capabilities`.
- **Failure modes:** Switching from `BLENDER_EEVEE` to `CYCLES` breaks `Shader to RGB` toon materials; rendering `CYCLES` on CPU at 4K without checking samples causes extreme render times.

## Validation checklist
- [ ] Chosen `engine` appears in `available_render_engines` from `scenesmith.get_capabilities`.
- [ ] Resolution, percentage, and `file_format` match preview vs final intent.
- [ ] GPU vs CPU device guidance is noted for `CYCLES` scenes.

## Example request
"Switch my Blender 5.2 scene to `CYCLES`, set 1920x1080 at 50% preview scale with PNG output, and check what else I should verify."

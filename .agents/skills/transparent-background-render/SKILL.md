---
name: transparent-background-render
description: Configure film transparency, RGBA PNG/EXR output, and edge/shadow-catcher checks for clean cutout product renders, sprites, and compositing plates. Use when rendering without a background.
---

## When to use
Use this skill when the user wants a transparent background (`RGBA` alpha channel) for e-commerce product cutouts, UI icons, 2D sprites, or compositing overlays. Do not use when a solid studio cyclorama or visible HDRI sky is required (`product-studio-lighting`).

## Required inputs
- Output file path and target format (`PNG` RGBA for web/UI, `OPEN_EXR` RGBA for compositing).
- Whether floor contact shadows are required (shadow catcher workflow note) and target resolution.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect current camera, lights, and render settings via `scenesmith.get_scene_summary`.
2. Ensure an active camera exists (`scenesmith.set_active_camera` or `scenesmith.create_camera` if missing) and verify no unwanted backdrop plane blocks the camera view (`scenesmith.list_objects`).
3. Configure transparent film and alpha-capable format via `scenesmith.configure_render`:
   - `film_transparent: true`
   - `file_format: "PNG"` (or `"OPEN_EXR"`; never `"JPEG"`, which drops alpha completely!)
   - Set desired `resolution_x`, `resolution_y`, `samples`, and `use_denoising`.
4. **Manual RGBA & Glass/Shadow-Catcher checks (`not_supported` directly in `configure_render` v0.1.0):**
   - Remind the user to confirm `Output -> Color -> RGBA` (not `RGB`) in `Output Properties`!
   - If the asset has refractive `GLASS`, note that `Cycles -> Film -> Transparent Glass` must be enabled manually if background alpha should pass through clear glass.
   - If a soft ground contact shadow is needed on transparent alpha, instruct the user to add a ground plane and enable `Object Properties -> Visibility -> Shadow Catcher` (Cycles).
5. Run `scenesmith.validate_scene` (`profile: "RENDER_READY"`). If the user approves rendering, execute `scenesmith.render_scene` (dry-run + `confirm_token`) and verify output via `scenesmith.get_render_status`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — check camera, lights, and backdrop objects.
- `scenesmith.list_objects` / `scenesmith.set_active_camera` — verify framing and check for occluding backdrop geometry.
- `scenesmith.configure_render` — enable `film_transparent: true` and `PNG`/`OPEN_EXR`.
- `scenesmith.validate_scene` — verify render readiness.
- `scenesmith.render_scene` / `scenesmith.get_render_status` — approved render execution and output file check.

## Safety and rollback
- Never set `file_format: "JPEG"` when transparency is requested. Never claim a render succeeded without checking `scenesmith.get_render_status`.
- **Failure modes:** Leaving `Color` on `RGB` instead of `RGBA` outputs a solid black background even with `film_transparent: true`; emissive glow/bloom in Compositor needs `Alpha` preservation or straight/premultiplied handling in PNG.

## Validation checklist
- [ ] `film_transparent` is `true` and `file_format` is `PNG` or `OPEN_EXR` (verified via `get_render_status`).
- [ ] User is reminded to verify `Color: RGBA` in Output Properties.
- [ ] No unintended backdrop object fills the camera frame behind the subject.

## Example request
"Configure my headphone scene for a 2048x2048 transparent-background PNG cutout render and run a preflight check."

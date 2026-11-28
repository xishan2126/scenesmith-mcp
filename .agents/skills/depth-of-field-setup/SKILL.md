---
name: depth-of-field-setup
description: "Configure physically plausible camera depth of field, focus distance or target, and f-stop bokeh bounds for hero renders."
---

## When to use
Use this skill when isolating a subject from foreground or background clutter using optical shallow focus, macro miniature falloff, or subtle portrait bokeh.

## Required inputs
- Target camera name (or permission to create a new camera) and focus subject object name.
- Desired look: subtle separation (`f/5.6–f/8`), classic portrait/product (`f/2.8–f/4.0`), or shallow macro (`f/1.4–f/2.0`, beware miniature effect).
- Focal length (`mm`) and render engine (`CYCLES` or `EEVEE`).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities` (verify `create_camera` DOF fields), and `scenesmith.get_scene_summary`.
2. Inspect both the camera and focus target via `scenesmith.inspect_object` to determine exact Euclidean camera-to-surface distance; remember focusing on an object's center when the front bezel needs sharpness can leave the front edge soft.
3. Configure DOF via `scenesmith.create_camera` (with `dof` focus distance/object, `fstop`, focal length, and `set_active=True`). Note: if modifying an existing camera's DOF sub-properties is not exposed directly (`not_supported` on update), create a clean replacement camera copying transforms via `create_camera` or guide the user to adjust `Camera Data -> Depth of Field -> Focus Object / F-Stop` in Blender UI.
4. Set preview samples high enough (`64–128` Cycles samples with denoiser enabled) via `scenesmith.configure_render`, because low sample counts (`< 32`) make out-of-focus bokeh edges look noisy or blotchy.
5. Run a preview render with `scenesmith.render_scene` (dry-run + `confirm_token`) and inspect focus crispness using `scenesmith.get_render_status`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Camera & subject audit | `scenesmith.get_capabilities`, `scenesmith.inspect_object` | Compute surface vs origin distance |
| DOF camera setup | `scenesmith.create_camera`, `scenesmith.set_active_camera` | Set focal length, focus distance/target, `fstop` |
| Existing camera edit fallback | Manual in Blender UI (`not_supported` if read-only) | Adjust `Depth of Field` panel directly |
| Bokeh sampling | `scenesmith.configure_render`, `scenesmith.render_scene`, `scenesmith.get_render_status` | Ensure sufficient samples (`>= 64`) |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before replacing an existing camera or raising render samples.
- Keep the original non-DOF camera until the preview render confirms the intended focal plane is tack-sharp.
- **Failure modes:** `f/0.5–f/1.0` on macro objects making the entire product blurry ("toy-scale" look), focusing on object origin instead of the front feature/eyes, or noisy bokeh from `<= 16` samples.

## Validation checklist
- [ ] Focus target or exact distance lands on the primary visual feature (e.g., dial, eyes, label), not an arbitrary back corner.
- [ ] `fstop` is physically plausible (`1.4–11.0`) for the scene's scale and focal length.
- [ ] Render samples and denoiser are tuned in `scenesmith.configure_render` to avoid bokeh grain.
- [ ] Preview render confirms sharp subject edge and smooth background blur.

## Example request
"Set up shallow depth of field at f/2.8 with an 85 mm lens focused on `Watch_Dial` while keeping the original `Cam_Wide` untouched."

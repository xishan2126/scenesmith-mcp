---
name: material-preview-audit
description: Set up a neutral lookdev lighting, camera, and color-management audit to inspect material shading accurately before sign-off. Use when validating material variants or diagnosing shading fidelity.
---

## When to use
Use this skill before final render or export sign-off to verify how materials respond under calibrated neutral lighting and `AgX` / `Standard` view transforms. Do not use for final artistic mood lighting (`product-studio-lighting` or `three-point-lighting`).

## Required inputs
- Target asset/object name(s) and material(s) to evaluate.
- Optional lookdev output image path if a preview render should be saved and inspected.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the target object (`scenesmith.inspect_object`) plus its material node tree (`scenesmith.inspect_node_tree`).
2. Save a checkpoint via `scenesmith.save_checkpoint` if the current scene already has custom production lighting you don't want disturbed.
3. Ensure neutral, uncolored reference illumination using `scenesmith.create_light`: create a soft neutral key `AREA` light (`color: [1.0, 1.0, 1.0]`, size `2.0 m`) and soft opposite fill `AREA` light so specular highlights and roughness contrast read clearly without color cast.
4. Frame the subject cleanly with `scenesmith.create_camera` (`lens: 50–85 mm`, `track_target: <object_name>`, `make_active: true`).
5. Configure neutral color management via `scenesmith.configure_render` (`view_transform: "AgX"`, `look: "None"`, moderate preview resolution e.g. `1024x1024`, `samples: 32–64`).
6. Run `scenesmith.validate_scene` (`profile: "RENDER_READY"`). If the user approves rendering a lookdev frame, execute the two-phase dry-run + `confirm_token` flow on `scenesmith.render_scene`, then verify the file via `scenesmith.get_render_status`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.inspect_object` / `scenesmith.inspect_node_tree` — inspect material and subject bounds.
- `scenesmith.save_checkpoint` — protect existing lighting setup before temporary lookdev changes.
- `scenesmith.create_light` / `scenesmith.create_camera` / `scenesmith.set_active_camera` — neutral lookdev rig.
- `scenesmith.configure_render` / `scenesmith.validate_scene` — configure neutral `AgX` preview and preflight.
- `scenesmith.render_scene` / `scenesmith.get_render_status` — dry-run, render on approval, and verify output file.

## Safety and rollback
- Never claim a preview render succeeded until `scenesmith.get_render_status` confirms the output file exists and has non-zero size.
- **Failure modes:** Evaluating PBR roughness under strongly tinted lights skews albedo perception; wrong `exposure` masks specular clipping.

## Validation checklist
- [ ] Neutral white lights (`[1, 1, 1]`) and `AgX` / `None` look are active for unbiased material inspection.
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) passes with active camera and zero missing textures.
- [ ] Preview render (if requested) was approved via `confirm_token` and verified via `scenesmith.get_render_status`.

## Example request
"Set up a neutral lookdev camera and lighting check for `Ceramic_Pitcher` and render a 1024x1024 AgX preview."

---
name: compositor-look-development
description: Prepare render/color baselines and guide restrained Blender Compositor post-processing graphs (Glare, Lens Distortion, Color Balance, Mist/Cryptomatte) without crushing dynamic range. Use for post-render polish.
---

## When to use
Use this skill when adding subtle optical bloom/glare, vignette, filmic color balance, or pass-based grading in Blender's Compositor. Do not use for material shader debugging (`shader-node-debug`) or pre-render scene lighting (`three-point-lighting`).

## Required inputs
- Target look (e.g., subtle `Fog Glow` bloom on emissives, warm/cool shadow-highlight grade, depth-of-field/mist haze, or crisp product clean-up).
- Whether output includes alpha transparency (`transparent-background-render`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect current scene/render state via `scenesmith.get_scene_summary` and `scenesmith.get_render_status`.
2. Ensure the base render color management (`view_transform: "AgX"` or `"Standard"`, neutral `exposure`) is cleanly calibrated via `scenesmith.configure_render` BEFORE stacking compositor grades—never use compositor curves to rescue an under-exposed or blown-out render!
3. Run `scenesmith.validate_scene` (`profile: "RENDER_READY"`) to confirm active camera and clean dependencies.
4. **Manual Compositor Graph step (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not create or edit `scene.node_tree` Compositor nodes via MCP. Provide a restrained, reproducible node recipe for the `Compositing` workspace (`Use Nodes` enabled):
   - **Bloom/Glare:** `Render Layers -> Glare (Fog Glow, Threshold: 1.0–2.0, Mix: 0.0, Size: 7)` — keep threshold `>= 1.0` so only true HDR highlights glow!
   - **Color Grade:** `Color Balance` (`Lift/Gamma/Gain` or `Offset/Power/Slope`, subtle `< 5–10%` shifts) before `Composite`.
   - **Optical Vignette / Distortion:** subtle `Lens Distortion` (`Dispersion: 0.002–0.005`, `Distort: -0.01..0.0`) only if photoreal camera imperfections are requested.
   - Connect final image (and `Alpha` if transparent) to `Composite` (and optional `Viewer` node).

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — check bridge and active color management.
- `scenesmith.get_render_status` — verify current render output settings.
- `scenesmith.configure_render` — stabilize `view_transform`, `look`, `exposure`, and output format.
- `scenesmith.validate_scene` — preflight render readiness before test render.

## Safety and rollback
- Save a checkpoint via `scenesmith.save_checkpoint` before heavy compositor experiments, and keep `Glare` `Threshold >= 1.0` so white studio backdrops don't bloom milky gray.
- **Failure modes:** Adding `Glare` with `Threshold: 0.0` washes out the entire frame; `Color Balance` before `AgX` vs after external EXR behaves differently if `Alpha` is premultiplied.

## Validation checklist
- [ ] Base `view_transform` and `exposure` are calibrated prior to compositing.
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) confirms active camera and clean scene state.
- [ ] Manual Compositor recipe preserves HDR highlight thresholds (`>= 1.0`) and alpha channel integrity if needed.

## Example request
"Add subtle sci-fi Fog Glow bloom on my visor lights and a cool shadow grade in the Compositor without washing out the studio background."

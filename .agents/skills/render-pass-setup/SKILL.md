---
name: render-pass-setup
description: Plan view layers, render passes (Z/Depth, Mist, Cryptomatte, AO, Diffuse/Glossy), and EXR output configuration, while guiding manual View Layer pass toggles in Blender. Use for compositing and relighting prep.
---

## When to use
Use this skill when preparing a scene to output separate AOVs/render passes (Cryptomatte object/material masks, Z-depth, Mist, Normal, Diffuse/Glossy/Emission passes) for Blender Compositor or external Nuke/Fusion/Resolve grading. Do not use for simple beauty-only PNG renders (`render-engine-configuration`).

## Required inputs
- Downstream compositing target (Blender Compositor vs external Nuke/After Effects/DaVinci Resolve) and needed passes (e.g., `Cryptomatte Object`, `Mist`, `Normal`, `AO`, `Diffuse/Glossy Direct/Indirect`).
- Output file path and whether multi-layer EXR is desired.

## Workflow
1. Verify connectivity with `scenesmith.ping` and `scenesmith.get_capabilities`.
2. Inspect current render engine, resolution, and scene setup via `scenesmith.get_scene_summary` and `scenesmith.get_render_status`.
3. Configure compatible high-bit-depth output via `scenesmith.configure_render`:
   - Set `file_format: "OPEN_EXR"` (required to preserve linear HDR passes without 8-bit clipping), desired `resolution_x` / `resolution_y`, and `output_path` if specified.
   - Verify engine (`CYCLES` supports full light-path passes + Cryptomatte; `BLENDER_EEVEE` supports Mist, Normal, AO, Cryptomatte, and limited light passes).
4. **Manual View Layer Passes step (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not toggle `view_layer.use_pass_*` booleans or configure `OPEN_EXR_MULTILAYER` codec (`DWAA`/`ZIP`) via MCP. Guide the user clearly in `Properties -> View Layer -> Passes`:
   - Enable `Data`: `Z`, `Mist` (set `World -> Mist Pass -> Start/Depth` to enclose scene bounds), `Normal`, `Vector` (for motion blur).
   - Enable `Cryptomatte`: `Object`, `Material`, `Asset` (`Levels: 6`).
   - Enable `Light` passes only if relighting/denoise splitting is needed.
   - In `Output Properties -> Output`, switch `File Format` to `OpenEXR MultiLayer` (`RGBA`, `Float (Half)` 16-bit, `ZIP` or `DWAA` compression).
5. Run `scenesmith.validate_scene` (`profile: "RENDER_READY"`) before rendering.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and engine availability.
- `scenesmith.get_scene_summary` / `scenesmith.get_render_status` — inspect current render and output setup.
- `scenesmith.configure_render` — set `OPEN_EXR`, engine, and resolution.
- `scenesmith.validate_scene` — confirm camera and render readiness.

## Safety and rollback
- Warn that multi-layer 32-bit Float EXR sequences consume large disk space (`Float (Half)` 16-bit is sufficient for most beauty/light passes; keep 32-bit only for raw `Z`/position passes).
- **Failure modes:** Saving multi-pass renders as `PNG` discards all extra passes and clips >1.0 HDR values; forgetting to configure `Mist Pass` Start/Depth results in a solid white or black mist pass.

## Validation checklist
- [ ] `file_format` is set to `OPEN_EXR` (with manual `OpenEXR MultiLayer` guidance for multi-AOV output).
- [ ] Engine compatibility (`CYCLES` vs `BLENDER_EEVEE`) for every requested pass is confirmed.
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) passes active camera and dependency checks.

## Example request
"Prepare my Cycles scene to output Cryptomatte Object/Material, Mist, and Diffuse/Glossy passes in EXR format."

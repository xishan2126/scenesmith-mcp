---
name: hdri-environment-setup
description: "Audit HDRI file dependencies, align look-dev cameras and calibration lights, and guide manual World shader HDRI setup in Blender."
---

## When to use
Use this skill when preparing an image-based environment lighting setup (`.exr` or `.hdr` dome) for realistic metallic reflections, automotive look-dev, or outdoor matching, while staying strictly within SceneSmith v0.1.0 boundaries.

## Required inputs
- Local `.exr` or `.hdr` environment file path (if already referenced in the `.blend` file) and desired rotation/strength.
- Target hero asset name and calibration needs (e.g., chrome/matte reference spheres, background transparency).

## Workflow
1. Run `scenesmith.ping` and `scenesmith.get_capabilities` to confirm bridge status and available lighting/render tools.
2. Call `scenesmith.get_project_dependencies` (or read `scenesmith://project/dependencies`) to verify whether existing `.exr`/`.hdr` environment textures are linked and present on disk (no missing paths).
3. Inspect current scene lighting and render settings via `scenesmith.get_scene_summary` and `scenesmith.list_objects` (`type_filter="LIGHT"`).
4. **Manual World Shader Step (`not_supported` in v0.1.0):** SceneSmith's typed tool catalog does not modify the Blender `World` shader node tree (`Background`, `Environment Texture`, `Mapping`, or `Texture Coordinate` nodes). Instruct the user clearly to connect the `.exr`/`.hdr` file in `Shader Editor -> World` (`Texture Coordinate (Generated) -> Mapping (Z Rotation) -> Environment Texture -> Background -> World Output`), and set `Background` strength (`0.5–2.0`).
5. Optionally create look-dev calibration primitives (`UV_SPHERE` chrome ball and matte gray ball) via `scenesmith.create_primitive` + `scenesmith.create_material` (`METAL` with `roughness: 0.02`, `PRINCIPLED` with `base_color: [0.18, 0.18, 0.18]`, `roughness: 0.55`) and `scenesmith.configure_principled` so the user can visually verify HDRI orientation and dynamic range.
6. Set `film_transparent` if only HDRI lighting (not background pixels) is desired via `scenesmith.configure_render`, then validate with `scenesmith.validate_scene` (`RENDER_READY`) and render a test frame via `scenesmith.render_scene`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Dependency & scene audit | `scenesmith.get_project_dependencies`, `scenesmith.get_scene_summary` | Verify `.exr`/`.hdr` links aren't broken |
| World HDRI wiring | Manual in Blender UI (`not_supported`) | Connect `Environment Texture` in World Shader Editor |
| Calibration spheres | `scenesmith.create_primitive`, `scenesmith.create_material`, `scenesmith.configure_principled` | Optional 18% gray + mirror chrome spheres |
| Film & test render | `scenesmith.configure_render`, `scenesmith.render_scene`, `scenesmith.get_render_status` | Toggle `film_transparent` and verify output |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before adding look-dev spheres or changing film transparency.
- Group calibration spheres in a temporary `LookDev_Calib` collection via `scenesmith.organize_collections` so they can be hidden or deleted via dry-run + `confirm_token` before final delivery.
- **Failure modes:** Missing `.hdr`/`.exr` relative path after moving folders, double-lighting from leftover scene lamps alongside a bright HDRI, or incorrect sRGB color space instead of Linear on `.exr` maps.

## Validation checklist
- [ ] `scenesmith.get_project_dependencies` reports zero missing environment image paths.
- [ ] User has completed or confirmed the manual World `Environment Texture` node setup.
- [ ] `film_transparent` and `AgX` view transform match final compositing needs.
- [ ] Test render via `scenesmith.get_render_status` confirms clean reflections on metallic surfaces.

## Example request
"Check if my studio HDRI path is intact, set up chrome and 18% gray calibration spheres next to `Watch_Case`, and tell me what to wire in the World shader."

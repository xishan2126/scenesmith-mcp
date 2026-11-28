---
name: three-point-lighting
description: "Build a balanced key, fill, and rim lighting rig around a subject using SceneSmith area or spot lights and verify shadow contrast."
---

## When to use
Use this skill when lighting a character, prop, or hero asset for clear form separation, readable surface texture, and controlled shadow contrast without washing out silhouettes.

## Required inputs
- Target subject object name or bounding center and approximate world dimensions (meters).
- Desired lighting mood (neutral studio, dramatic high-contrast, or soft editorial) and key-to-fill ratio (typically `2:1` to `8:1`).
- Optional active camera name to align key/rim angles relative to the lens axis.

## Workflow
1. Verify bridge connection with `scenesmith.ping` and confirm lighting limits via `scenesmith.get_capabilities`.
2. Inspect the scene units, active engine, and target bounds using `scenesmith.get_scene_summary` and `scenesmith.inspect_object`.
3. Place the **Key Light** via `scenesmith.create_light` (`AREA` or `SPOT`) at `30°–45°` horizontally off the camera-to-subject axis and `30°–45°` elevation; set size to `0.5–1.5x` subject width for soft shadows and base power scaled to distance squared (e.g., `150–600 W` at `2–4 m`).
4. Place the **Fill Light** via `scenesmith.create_light` (`AREA`) on the opposite side (`-35°` to `-60°` azimuth, `0°–15°` elevation) with larger emitter size (`1.5–3x` key size) and `15%–45%` of key power (`5400–6500 K` cool-neutral tint if key is `4500–5500 K` warm).
5. Place the **Rim (Back) Light** behind the subject (`135°–165°` from camera axis, `20°–45°` elevation) at `0.8–1.5x` key power and narrow spread/size to carve a crisp edge highlight.
6. Organize all three lights into a dedicated lighting collection with `scenesmith.organize_collections` (dry-run + `confirm_token`).
7. Configure a preview render (`EEVEE` or low-sample `CYCLES`, `50%` resolution) via `scenesmith.configure_render`, run `scenesmith.render_scene` after approval, and inspect exposure via `scenesmith.get_render_status`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Preflight & bounds | `scenesmith.ping`, `scenesmith.get_capabilities`, `scenesmith.inspect_object` | Read subject dimensions and world scale |
| Light creation | `scenesmith.create_light`, `scenesmith.transform_object` | `AREA` or `SPOT` within typed power/size bounds |
| Light grouping | `scenesmith.organize_collections` | Requires dry-run and `confirm_token` |
| Preview verify | `scenesmith.configure_render`, `scenesmith.render_scene`, `scenesmith.get_render_status` | Confirm highlight clipping and fill ratio |

## Safety and rollback
- Save a baseline checkpoint via `scenesmith.save_checkpoint` before deleting or replacing existing scene lights.
- Never replace existing lights without previewing `scenesmith.delete_objects` dry-run counts and obtaining `confirm_token`.
- **Failure modes:** Over-bright key lights clipping albedo above `0.95`, fill light placed too close causing flat double-shadows, or rim light spilling directly into the camera lens.

## Validation checklist
- [ ] Key, fill, and rim lights sit in a named lighting collection with clear suffixes (`_Key`, `_Fill`, `_Rim`).
- [ ] Fill power is strictly below key power (`0.15x–0.45x`) to preserve directional modeling.
- [ ] Preview render via `scenesmith.render_scene` shows clean silhouette separation without blown-out highlights.
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) reports no missing camera or zero-power light warnings.

## Example request
"Set up a 4:1 three-point lighting rig around `Hero_Headphones` for our `Cam_Main` view using warm key and cool fill area lights."

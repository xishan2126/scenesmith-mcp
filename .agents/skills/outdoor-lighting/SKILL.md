---
name: outdoor-lighting
description: "Configure daylight, golden-hour, or overcast exterior lighting using SceneSmith sun and sky-fill lights with realistic shadow angles."
---

## When to use
Use this skill when lighting architectural exteriors, terrain, foliage, or vehicles outdoors where directional solar shadows and sky-dome bounce fill define time of day.

## Required inputs
- Exterior scene bounds and primary orientation (north/front axis) from user or scene layout.
- Time-of-day target: midday clear, golden hour, overcast, or dusk.
- Desired shadow softness (sun angular diameter in degrees) and render engine (`CYCLES` or `EEVEE`).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to inspect scene scale, active lights, and engine settings.
2. List existing lights via `scenesmith.list_objects` (`type_filter="LIGHT"`) so competing interior or default point lights are identified before adding outdoor lamps.
3. Create the primary **Sun** lamp with `scenesmith.create_light` (`SUN`):
   - **Midday:** elevation `55°–75°`, power `4.0–6.0`, angle `0.5°–1.5°`, warm-white tint (`5500–6000 K` equivalent RGB).
   - **Golden hour:** elevation `6°–18°`, power `2.5–4.5`, angle `1.5°–3.5°`, warm amber tint.
   - **Overcast:** elevation `35°–55°`, lower power `0.8–1.8`, wide angle `15°–45°` for diffused shadows.
4. Orient the sun azimuth using `scenesmith.transform_object` (`35°–65°` cross-lighting relative to the active camera) to reveal facade depth and terrain relief.
5. Because SceneSmith v0.1.0 does not automate Nishita Sky Texture or World shader node wiring (`not_supported` via v1 typed tools), guide the user to set a `Sky Texture` node in Blender's World Shader Editor if physical atmospheric sky scatter is needed, or approximate sky fill with a large low-power cool-blue overhead `AREA` fill light (`20–50 m` span, gentle fill).
6. Adjust `configure_render` exposure/view transform (`AgX`, `Medium High Contrast` or `None`) and test shadow density with `scenesmith.render_scene` after confirmation.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Audit existing lights | `scenesmith.list_objects`, `scenesmith.get_scene_summary` | Identify legacy point/sun lamps |
| Solar setup | `scenesmith.create_light`, `scenesmith.transform_object` | `SUN` lamp angle (`0.5°–45°`) and elevation |
| World sky shader | Manual in Blender UI (`not_supported`) | Add Nishita `Sky Texture` in World shader |
| Exposure & test | `scenesmith.configure_render`, `scenesmith.render_scene`, `scenesmith.get_render_status` | Verify shadow contrast and outdoor exposure |

## Safety and rollback
- Save a checkpoint with `scenesmith.save_checkpoint` before deleting legacy lamps or shifting solar azimuths.
- Use `scenesmith.delete_objects` only after reviewing the dry-run object list and passing `confirm_token`.
- **Failure modes:** `SUN` power set in hundreds like `AREA` lights (causing extreme overexposure above `10.0`), sun pointing straight down camera axis (flattening depth), or unscaled scene causing shadow bias artifacts.

## Validation checklist
- [ ] Exactly one primary `SUN` light is active unless stylized multi-sun lighting is requested.
- [ ] Sun elevation and angular diameter match the requested weather and time of day.
- [ ] Manual World sky shader note was communicated if physical sky dome reflections are required.
- [ ] Test render verified via `scenesmith.get_render_status` shows natural highlight-to-shadow balance.

## Example request
"Light `Courtyard_Scene` for late golden hour with long warm shadows crossing from the left at 12 degrees elevation."

---
name: product-studio-lighting
description: "Create a controlled commercial product studio lighting setup with cyclorama backdrop, softbox area lights, and specular gradient strips."
---

## When to use
Use this skill for e-commerce, industrial design, packaging, or hardware hero renders where clean specular gradients, grounded contact shadows, and an uncluttered sweep backdrop are required.

## Required inputs
- Product object or collection name and exact bounding dimensions (meters).
- Surface finish profile (matte plastic, brushed metal, glossy glass, or mixed) to size specular strips.
- Target render aspect ratio, background tone (neutral light gray, dark charcoal, or pure white), and output path.

## Workflow
1. Run `scenesmith.ping` and `scenesmith.get_scene_summary` to confirm scene units (prefer metric `1.0`) and current render engine (`CYCLES` recommended for accurate glossy falloff).
2. Inspect the hero asset dimensions via `scenesmith.inspect_object` and verify materials via `scenesmith.inspect_node_tree` so roughness values are calibrated before lighting.
3. Build a studio sweep/floor base with `scenesmith.create_primitive` (`PLANE` sized `6–12x` product footprint), assign a neutral `PRINCIPLED` studio material (`roughness` `0.65–0.85`, `base_color` `0.15–0.75`) via `scenesmith.create_material` and `scenesmith.assign_material`. Note: curved cyclorama bevel extrusion beyond primitive placement requires manual Edit Mode shaping in Blender UI (`not_supported` directly via v1 mesh editing).
4. Add an overhead diffuser (`AREA` light, `2–4x` product width, soft `200–500 W`) and two flanking vertical strip softboxes (`AREA` lights tilted `35°–55°` inward, `100–350 W`) via `scenesmith.create_light` to produce smooth specular bands across curved bevels.
5. Add a low-intensity frontal bounce or kick light (`30–80 W`) if dark undersides lose legibility, adjusting angles with `scenesmith.transform_object`.
6. Frame the product with `scenesmith.create_camera` (`50–85 mm` focal length to avoid wide-angle distortion) and `scenesmith.set_active_camera`.
7. Set `AgX` view transform and studio resolution via `scenesmith.configure_render`, validate with `scenesmith.validate_scene` (`RENDER_READY`), and run a preview via `scenesmith.render_scene`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Asset & material check | `scenesmith.inspect_object`, `scenesmith.inspect_node_tree` | Check scale and specular roughness |
| Studio floor & material | `scenesmith.create_primitive`, `scenesmith.create_material`, `scenesmith.assign_material` | Matte sweep surface (`roughness` `0.65–0.85`) |
| Softbox rig | `scenesmith.create_light`, `scenesmith.transform_object` | Overhead + side strip `AREA` emitters |
| Camera & render | `scenesmith.create_camera`, `scenesmith.configure_render`, `scenesmith.render_scene` | `50–85 mm` lens; dry-run + `confirm_token` for render |

## Safety and rollback
- Save a `.blend` checkpoint with `scenesmith.save_checkpoint` before adding studio geometry or modifying existing camera rigs.
- Use `scenesmith.organize_collections` (with dry-run and `confirm_token`) to isolate `Studio_Rig` from deliverable product geometry so studio objects can be excluded cleanly before asset export.
- **Failure modes:** Strip lights visible directly in camera frame, `roughness` too low (`< 0.1`) on floor creating distracting reflections, or focal length `< 35 mm` distorting product proportions.

## Validation checklist
- [ ] Product rests cleanly at `Z = 0` on the studio plane without clipping or floating.
- [ ] Strip and overhead `AREA` lights are outside the active camera frustum.
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) passes with `AgX` color management and active camera set.
- [ ] Preview output verified via `scenesmith.get_render_status` shows smooth bevel highlights and readable shadow grounding.

## Example request
"Build a dark-charcoal product studio rig for `Espresso_Machine_Body` using two side strip softboxes, an overhead diffuser, and an 85 mm hero camera."

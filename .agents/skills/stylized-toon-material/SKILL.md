---
name: stylized-toon-material
description: Create stylized or cel-shaded materials using SceneSmith's TOON preset and guide manual Shader-to-RGB / ColorRamp toon graph customization in Blender. Use for anime, cartoon, and graphic NPR looks.
---

## When to use
Use this skill for non-photorealistic (NPR) cel-shaded, comic, or stylized graphic materials. Do not use for physically based realism (`principled-material-builder` or `pbr-material-setup`).

## Required inputs
- Target object name(s), shadow/midtone/highlight palette colors, and target render engine (`BLENDER_EEVEE` strongly recommended for `Shader to RGB` toon ramps).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the scene render engine via `scenesmith.get_scene_summary` plus target object via `scenesmith.inspect_object`.
2. Create the stylized base material via `scenesmith.create_material` (`preset: "TOON"`, `base_color: [R, G, B]`).
3. Assign it to the object via `scenesmith.assign_material` and inspect its created nodes using `scenesmith.inspect_node_tree`.
4. **Render engine & manual toon-ramp guidance:**
   - If the scene uses `CYCLES`, warn the user that Blender's `Shader to RGB` node (needed for stepped lighting bands) only works in `BLENDER_EEVEE`! Offer to switch engine via `scenesmith.configure_render` (`engine: "BLENDER_EEVEE"`).
   - Because arbitrary `ShaderNodeShaderToRGB` and `ShaderNodeValToRGB` (ColorRamp) stop editing is `not_supported` via v0.1.0 MCP tools, instruct the user clearly on customizing the `Diffuse BSDF -> Shader to RGB -> ColorRamp (Constant interpolation, 2–3 stops) -> Material Output` chain and setting `View Transform` to `Standard` via `scenesmith.configure_render` (`view_transform: "Standard"`) for crisp graphic colors without AgX/Filmic desaturation.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — check connection and active render engine.
- `scenesmith.inspect_object` — verify target object and slots.
- `scenesmith.create_material` (`preset: "TOON"`) / `scenesmith.assign_material` — create and assign toon base shader.
- `scenesmith.configure_render` — optionally switch to `BLENDER_EEVEE` and `Standard` view transform.
- `scenesmith.inspect_node_tree` — verify node graph output connection.

## Safety and rollback
- Warn before changing global scene `view_transform` (`AgX` -> `Standard`) if photoreal assets share the same scene.
- **Failure modes:** Leaving `Shader to RGB` inside a `CYCLES` scene renders black; `AgX` or `Filmic` view transforms compress saturated comic/anime colors.

## Validation checklist
- [ ] `TOON` material is created, assigned, and verified with `scenesmith.inspect_node_tree`.
- [ ] Render engine compatibility (`BLENDER_EEVEE` for `Shader to RGB`) is verified.
- [ ] Color-management trade-off (`Standard` vs `AgX`) is explicitly confirmed.

## Example request
"Set up a cel-shaded teal toon material for `Mech_Chibi` and configure the scene for crisp EEVEE graphic colors."

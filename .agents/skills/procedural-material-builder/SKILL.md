---
name: procedural-material-builder
description: Plan and build textureless procedural Blender materials using Principled presets, color-variation node groups, and manual Shader Editor procedural node guidance. Use when materials should be resolution-independent without external images.
---

## When to use
Use this skill when a user requests a procedural look (noise-driven wear, procedural color variants, matte/glossy base shaders) without external image dependencies. For image-backed PBR maps, use `pbr-material-setup` instead.

## Required inputs
- Target object(s), desired surface aesthetic (e.g., brushed metal, painted plaster, ceramic, anodized aluminum), and base color palette.
- Render engine target (`BLENDER_EEVEE` or `CYCLES`).

## Workflow
1. Verify bridge connection with `scenesmith.ping` and `scenesmith.get_capabilities`.
2. Inspect target object(s) via `scenesmith.inspect_object` and active render settings via `scenesmith.get_scene_summary`.
3. Create the baseline shader via `scenesmith.create_material` (`PRINCIPLED`, `METAL`, `GLASS`, `PLASTIC`, `FABRIC`, `TOON`, or `EMISSION`) and tune physical ranges with `scenesmith.configure_principled`.
4. When a reusable parameterized color-shift/variation group is needed across variants, create SceneSmith's `PBR_COLOR_VARIANT` shader node group via `scenesmith.create_node_group` (`group_type: "PBR_COLOR_VARIANT"`, `target_name: <material_name>`).
5. Assign the material via `scenesmith.assign_material` and inspect the graph via `scenesmith.inspect_node_tree`.
6. **Manual Shader Editor step (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not add arbitrary `ShaderNodeTexNoise`, `ShaderNodeTexVoronoi`, `ShaderNodeValToRGB`, or `ShaderNodeMapping` nodes via MCP. Clearly guide the user to open Shader Editor and wire `Texture Coordinate (Object) -> Mapping -> Noise Texture -> ColorRamp -> Roughness / Bump -> Normal` with suggested scale/detail ranges (e.g., macro scale `2.0–8.0`, micro scale `40.0–120.0`, bump distance `0.002–0.01 m`).

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and supported templates.
- `scenesmith.inspect_object` / `scenesmith.get_scene_summary` — inspect target and engine.
- `scenesmith.create_material` / `scenesmith.configure_principled` / `scenesmith.assign_material` — build and assign base shader.
- `scenesmith.create_node_group` (`PBR_COLOR_VARIANT`) — add supported reusable color variation group.
- `scenesmith.inspect_node_tree` — verify node links and output connection.

## Safety and rollback
- Do not fabricate procedural `Noise`/`Voronoi` node creation via MCP; label manual Shader Editor additions transparently.
- **Failure modes:** Using `Generated` coordinates on non-uniformly scaled objects stretches procedural patterns; apply or normalize object scale first (`units-and-scale`).

## Validation checklist
- [ ] Base shader is created, configured, and assigned to the target object.
- [ ] `scenesmith.inspect_node_tree` reports `output_connected: true`.
- [ ] Manual Shader Editor steps specify exact coordinate space (`Object`), scale, and bump distance (`<= 0.02 m`).

## Example request
"Create a procedural painted ceramic material for `Vase_Hero` with subtle surface roughness variation and a reusable color variant group."

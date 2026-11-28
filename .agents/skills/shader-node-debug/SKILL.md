---
name: shader-node-debug
description: Diagnose broken, black, pink/magenta, or washed-out materials by inspecting shader node trees, missing image dependencies, color spaces, and output connections. Use when a material renders unexpectedly.
---

## When to use
Use this skill whenever an object renders bright magenta (missing texture), pitch black (disconnected Material Output, bad metallic/normal, or missing lights), or washed-out/plastic (wrong `sRGB` vs `Non-Color` space). Do not use for Geometry Nodes debugging (`geometry-node-debug`).

## Required inputs
- Problematic object name or material name, plus symptom description (pink, black, overly glossy, flat, invisible).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the object via `scenesmith.inspect_object` to confirm assigned material slots (check for `None` empty slots or wrong slot indices).
2. Inspect the material's node graph via `scenesmith.inspect_node_tree` (`target_type: "MATERIAL"`, `target_name: <material_name>`):
   - Check `output_connected`: if `false`, the `Material Output` surface socket has no incoming link!
   - Check `warnings` for unlinked nodes, missing image datablocks, or unsupported nodes.
3. Audit external image status and color spaces via `scenesmith.get_project_dependencies`:
   - `exists: false` on unpacked images explains **magenta/pink** renders.
   - `sRGB` on roughness/metallic/normal maps causes washed-out speculars or tilted normals; `Non-Color` on albedo washes out colors.
4. Check scene lighting/camera context via `scenesmith.get_scene_summary` (pure metals appear black with zero lights/world).
5. Apply supported repairs: re-assign missing slots (`scenesmith.assign_material`), fix Principled values (`scenesmith.configure_principled`), or re-connect valid local textures with corrected `color_space` (`scenesmith.connect_texture`). For missing `Material Output` links or custom math nodes, guide the user in Shader Editor (`not_supported` arbitrary link wiring in v0.1.0).

## Tool mapping
- `scenesmith.ping` / `scenesmith.inspect_object` — verify object material slots.
- `scenesmith.inspect_node_tree` — check `output_connected`, node types, and warnings.
- `scenesmith.get_project_dependencies` — check missing image paths and `colorspace`.
- `scenesmith.get_scene_summary` — check scene lighting/engine context.
- `scenesmith.configure_principled` / `scenesmith.connect_texture` / `scenesmith.assign_material` — repair supported settings.

## Safety and rollback
- Never fabricate missing texture files or guess paths outside user-approved locations.
- **Failure modes:** Blaming the shader when the scene has zero lights or camera is inside geometry; forgetting that `Normal Map` requires tangent-space UVs.

## Validation checklist
- [ ] `scenesmith.inspect_node_tree` reports `output_connected: true`.
- [ ] `scenesmith.get_project_dependencies` shows `exists: true` (or packed) and accurate `sRGB`/`Non-Color` settings.
- [ ] Object has no unintended empty material slots.

## Example request
"`Hero_Helmet` renders bright magenta in viewport and its roughness looks shiny like chrome—diagnose the shader."

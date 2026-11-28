---
name: pbr-material-setup
description: Connect a complete PBR image texture set (Base Color, Roughness, Metallic, Normal, Emission, Alpha) with accurate color-space settings and node verification. Use when the user supplies local PBR texture maps for a material.
---

## When to use
Use this skill when wiring an existing set of PBR texture maps (`albedo`/`base_color`, `roughness`, `metallic`, `normal`, `emission`, `alpha`) onto a Blender material. Do not use this skill when building purely procedural materials without image files (use `procedural-material-builder`) or when assigning single numeric Principled sliders (use `principled-material-builder`).

## Required inputs
- Target object name(s) and material name (or slot index `0..32`).
- Explicit local file paths for each texture map (must exist on disk; SceneSmith never guesses or downloads textures).
- Normal map convention (`OpenGL` default in Blender vs `DirectX` green-channel note) and whether the mesh already has valid UVs.

## Workflow
1. Verify Blender connectivity and capabilities with `scenesmith.ping` and `scenesmith.get_capabilities`.
2. Inspect the target object via `scenesmith.inspect_object` and verify it has at least one UV layer using `scenesmith.audit_uvs`. If UVs are missing, run `scenesmith.unwrap_uvs` first.
3. Create the base material via `scenesmith.create_material` (`preset: "PRINCIPLED"`) if it does not already exist, and assign it with `scenesmith.assign_material`.
4. Connect each verified local texture using `scenesmith.connect_texture` with strict color-space rules:
   - `BASE_COLOR` -> `color_space: "sRGB"`
   - `EMISSION` -> `color_space: "sRGB"`
   - `ROUGHNESS` -> `color_space: "Non-Color"`
   - `METALLIC` -> `color_space: "Non-Color"`
   - `NORMAL` -> `color_space: "Non-Color"` (inserts a `Normal Map` node automatically)
   - `ALPHA` -> `color_space: "Non-Color"`
5. If an `Ambient Occlusion` or `Height/Displacement` map was supplied, note that AO multiply blending and vector displacement wiring are manual in the Shader Editor (`not_supported` directly in `connect_texture` v0.1.0) and guide the user cleanly.
6. Verify the final node graph via `scenesmith.inspect_node_tree` and check external file references with `scenesmith.get_project_dependencies`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — session and bridge check.
- `scenesmith.inspect_object` / `scenesmith.audit_uvs` — verify target object and UV readiness.
- `scenesmith.create_material` / `scenesmith.assign_material` — create and bind material slot.
- `scenesmith.connect_texture` — wire local image maps with explicit `sRGB` vs `Non-Color`.
- `scenesmith.inspect_node_tree` / `scenesmith.get_project_dependencies` — verify links and file paths.

## Safety and rollback
- Never invent or traverse parent directories (`..`) for texture paths; use explicit local paths validated by `connect_texture`.
- **Failure modes:** Connecting `Roughness` or `Normal` with `sRGB` instead of `Non-Color` skews gamma and produces blown-out roughness or skewed tangent normals; missing UVs collapse textures to a single texel.

## Validation checklist
- [ ] Target mesh has a valid UV layer confirmed by `scenesmith.audit_uvs`.
- [ ] `BASE_COLOR`/`EMISSION` use `sRGB`; `ROUGHNESS`/`METALLIC`/`NORMAL`/`ALPHA` use `Non-Color`.
- [ ] `scenesmith.inspect_node_tree` confirms `output_connected: true` and zero missing image paths.

## Example request
"Set up a PBR material `Mat_Crate_Wood` on `Supply_Crate` using `C:/Assets/wood_albedo.png`, `C:/Assets/wood_rough.png`, and `C:/Assets/wood_normal.png`."

---
name: texture-image-assignment
description: Link validated local PBR texture maps to Principled BSDF shader roles with accurate sRGB vs Non-Color color space settings.
---

## When to use
Use this skill when connecting downloaded or baked image texture sets (Albedo/Base Color, Roughness, Metallic, Normal, Emission, Alpha) to a Blender material cleanly without broken paths or color-space bugs.

## Required inputs
- Target material name (or object name + new material name/preset).
- Validated local image file paths mapped to roles (`BASE_COLOR`, `ROUGHNESS`, `METALLIC`, `NORMAL`, `EMISSION`, `ALPHA`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect existing materials/objects via `scenesmith.inspect_object` or `scenesmith.inspect_node_tree` (`target_type: "MATERIAL"`).
2. Create the target material if it doesn't exist yet via `scenesmith.create_material` (`preset: "PRINCIPLED"` or `"METAL"`/`"PLASTIC"`/`"FABRIC"`), and assign it to the object with `scenesmith.assign_material`.
3. Connect each texture map using `scenesmith.connect_texture`:
   - `BASE_COLOR`: `colorspace: "sRGB"` -> links to `Base Color`.
   - `EMISSION`: `colorspace: "sRGB"` -> links to `Emission Color` (pair with `scenesmith.configure_principled` `{"emission_strength": 1.0..10.0}` since default strength may be `0.0`).
   - `ROUGHNESS`: `colorspace: "Non-Color"` -> links to `Roughness`.
   - `METALLIC`: `colorspace: "Non-Color"` -> links to `Metallic`.
   - `NORMAL`: `colorspace: "Non-Color"` -> automatically inserts `ShaderNodeNormalMap` and links `Color -> Normal -> Principled BSDF.Normal`.
   - `ALPHA`: `colorspace: "Non-Color"` -> links to `Alpha`.
4. Note v1 boundaries honestly:
   - `AMBIENT_OCCLUSION`, `HEIGHT`/`DISPLACEMENT`, `ORM` channel-split (`Separate Color`), `UV` tiling (`Mapping` node scale), and `Normal` DirectX-vs-OpenGL green-channel inversion are `not_supported` via `connect_texture`; guide the user to add those nodes manually if using packed ORM or DirectX maps.
5. Verify the completed graph using `scenesmith.inspect_node_tree` (`target_type: "MATERIAL"`) and `scenesmith.get_project_dependencies` (`exists: true`, expected `colorspace`).

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.inspect_node_tree` — check existing material slots and node connections.
- `scenesmith.create_material` / `scenesmith.assign_material` — create and bind material to object slot.
- `scenesmith.connect_texture` — load validated image files and wire into Principled BSDF / Normal Map nodes.
- `scenesmith.configure_principled` — set scalar defaults (`emission_strength`, `ior`, `specular_ior_level`) alongside textures.
- `scenesmith.get_project_dependencies` — verify loaded image paths and colorspaces.

## Safety and rollback
- `connect_texture` validates local paths (`must_exist=True`) and rejects path traversal, UNC paths, and unsupported extensions (allowed: `.png`, `.jpg`, `.jpeg`, `.tga`, `.exr`, `.tif`, `.tiff`, `.webp`, `.bmp`).
- Failure mode: linking a `NORMAL` or `ROUGHNESS` map as `sRGB` shifts midtones and breaks specular response; always verify `colorspace == "Non-Color"` in `get_project_dependencies`.

## Validation checklist
- Every connected texture appears in `get_project_dependencies.images` with `exists: true` and correct `colorspace` (`sRGB` vs `Non-Color`).
- `inspect_node_tree` confirms `output_connected: true` and `ShaderNodeNormalMap` present for `NORMAL` maps.
- `EMISSION` maps have non-zero `emission_strength` configured via `configure_principled`.

## Example request
"Create material `Mat_PaintedSteel`, assign it to `Door_Panel`, and connect local Base Color, Roughness, Metallic, and Normal PNG textures."

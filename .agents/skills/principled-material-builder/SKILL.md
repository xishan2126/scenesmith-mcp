---
name: principled-material-builder
description: Create, assign, and fine-tune Principled BSDF materials using SceneSmith's allowlisted shader parameters and presets.
---

## When to use
Use this skill when building or adjusting physically based materials (`PRINCIPLED`, `METAL`, `GLASS`, `PLASTIC`, `FABRIC`, `EMISSION`) using exact numeric sliders without needing external textures yet.

## Required inputs
- Target material name and preset (`PRINCIPLED`, `METAL`, `GLASS`, `PLASTIC`, `FABRIC`, or `EMISSION`).
- Optional object name(s) and `slot_index` (`0..32`) for assignment, plus desired Principled BSDF properties.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect target object(s) via `scenesmith.inspect_object` (`materials`) or existing material tree via `scenesmith.inspect_node_tree` (`target_type: "MATERIAL"`).
2. Create the material via `scenesmith.create_material` (`name`, `preset`, optional `base_color` `[R,G,B]` or `[R,G,B,A]` in `0.0..1.0`).
3. Dial exact physical values via `scenesmith.configure_principled` using **only** allowlisted parameters:
   - `base_color` (`[R,G,B(,A)]` `0..1`)
   - `metallic` (`0.0..1.0`)
   - `roughness` (`0.0..1.0`)
   - `ior` (`1.0..3.0`)
   - `alpha` (`0.0..1.0`)
   - `specular_ior_level` (`0.0..1.0`)
   - `transmission_weight` (`0.0..1.0`)
   - `coat_weight` (`0.0..1.0`), `coat_roughness` (`0.0..1.0`)
   - `sheen_weight` (`0.0..1.0`)
   - `emission_color` (`[R,G,B(,A)]`), `emission_strength` (`0.0..1000.0`)
   Note: `subsurface_weight`, `anisotropic`, and `transmission_roughness` are not in the v1 allowlist (`not_supported`); guide the user in Shader Editor if subsurface scattering is needed.
4. Assign the material to target object(s) with `scenesmith.assign_material` (`object_name`, `material_name`, `slot_index` `0..32`).
5. Inspect the resulting shader tree via `scenesmith.inspect_node_tree` to verify `BSDF_PRINCIPLED -> OUTPUT_MATERIAL` connectivity (`output_connected: true`).

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — check existing object material slots.
- `scenesmith.create_material` — instantiate material from preset (`PRINCIPLED`, `METAL`, `GLASS`, `PLASTIC`, `FABRIC`, `EMISSION`).
- `scenesmith.configure_principled` — set allowlisted Principled BSDF socket defaults with range validation.
- `scenesmith.assign_material` — bind material to object slot `0..32`.
- `scenesmith.inspect_node_tree` — confirm material node graph integrity.

## Safety and rollback
- Note that `create_material` always creates a new material (Blender appends `.001` if a name already exists); inspect existing materials or use `configure_principled` directly when updating an existing material.
- Failure mode: setting `metallic: 1.0` with very dark `base_color` (`[0,0,0]`) absorbs all light; keep realistic metal albedos (`0.5–0.95` linear).

## Validation checklist
- Material is assigned to the intended object and `slot_index`.
- All `configure_principled` parameters fall within physical ranges (`0..1`, `ior` `1..3`, `emission_strength` `0..1000`).
- `inspect_node_tree` confirms `output_connected: true`.

## Example request
"Build a clear-coated automotive red paint material called `Mat_CarPaint_Red` (`roughness: 0.25`, `coat_weight: 1.0`, `coat_roughness: 0.04`) and assign it to `Car_Body`."

---
name: metal-material
description: Create physically plausible metallic shaders (steel, aluminum, brass, copper, chrome) using SceneSmith's METAL preset and calibrated Principled BSDF parameters. Use for conductive metallic surfaces.
---

## When to use
Use this skill for bare, brushed, polished, or satin metals such as chrome, stainless steel, brushed aluminum, gold, copper, or brass. Do not use for painted metal car paint or coated dielectrics (use `principled-material-builder` or `plastic-material`).

## Required inputs
- Metal alloy/finish (e.g., mirror chrome, satin aluminum, aged brass, brushed steel) and target object name(s).
- Optional roughness or normal texture file paths if surface wear/brushing is image-driven.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect target object(s) via `scenesmith.inspect_object`.
2. Create a metallic material via `scenesmith.create_material` (`preset: "METAL"`) using realistic linear RGB metal reflectances:
   - Chrome / Silver: `[0.85, 0.86, 0.88]`, roughness `0.03–0.12`
   - Brushed Steel / Aluminum: `[0.70, 0.72, 0.75]`, roughness `0.22–0.38`
   - Brass: `[0.88, 0.72, 0.32]`, roughness `0.15–0.32`
   - Copper: `[0.92, 0.56, 0.44]`, roughness `0.15–0.30`
3. Refine settings with `scenesmith.configure_principled`: keep `metallic: 1.0`, `roughness` within `0.02..0.55`, and `specular_ior_level: 0.5`.
4. If the user supplied brushed roughness or normal maps, wire them via `scenesmith.connect_texture` with `color_space: "Non-Color"`. Note that `anisotropic` rotation is not in v0.1.0's `configure_principled` allowlist (`not_supported`); instruct the user if directional anisotropic highlights are required.
5. Assign via `scenesmith.assign_material` and verify with `scenesmith.inspect_node_tree`. Check scene lighting via `scenesmith.get_scene_summary` because metals look pitch black in an empty black world.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.get_scene_summary` — check slots and lighting environment.
- `scenesmith.create_material` (`preset: "METAL"`) / `scenesmith.configure_principled` — configure metallic response.
- `scenesmith.connect_texture` — optional `Non-Color` roughness/normal maps.
- `scenesmith.assign_material` / `scenesmith.inspect_node_tree` — assign and validate graph.

## Safety and rollback
- Verify scene contains lights or a non-black World before judging metal lookdev; pure metals reflect their environment rather than diffuse light.
- **Failure modes:** Using dark `base_color` (`< 0.4` linear) on `metallic: 1.0` produces unrealistic black/dead metal; `metallic` values between `0.2` and `0.8` look muddy for raw bare metals.

## Validation checklist
- [ ] `metallic` is `1.0` and `base_color` matches physical linear metal reflectance (`0.50..0.95`).
- [ ] Roughness/normal maps (if connected) use `Non-Color`.
- [ ] Scene has light sources or HDRI/world lighting so reflections read cleanly.

## Example request
"Create a satin brass material `Mat_Brass_Satin` with roughness `0.24` and assign it to `Watch_Bezel`."

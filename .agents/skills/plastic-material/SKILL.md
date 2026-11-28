---
name: plastic-material
description: Create realistic plastic, polymer, matte rubber, or coated ABS materials using SceneSmith's PLASTIC preset and calibrated roughness/IOR/coat values. Use for consumer products, housings, toys, and props.
---

## When to use
Use this skill for non-metallic synthetic polymers: injection-molded ABS, matte polypropylene, glossy acrylic, or soft-touch silicone/rubber. Do not use for conductive metals (`metal-material`) or transmissive glass (`glass-material`).

## Required inputs
- Target object name(s), material name, polymer finish (`glossy`, `satin/ABS`, `matte`, or `rubber`), and base color.
- Optional micro-roughness texture map path if fine grain/orange-peel detail is provided.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect target object(s) via `scenesmith.inspect_object`.
2. Create the shader via `scenesmith.create_material` (`preset: "PLASTIC"`).
3. Configure physical dielectric values with `scenesmith.configure_principled`:
   - `metallic`: `0.0`
   - `ior`: `1.45–1.55` (standard polymers/acrylics)
   - `specular_ior_level`: `0.5` (`0.25–0.4` for dull matte rubber)
   - `roughness`: `0.08–0.18` (glossy), `0.25–0.42` (textured ABS), `0.55–0.85` (matte rubber)
   - `coat_weight` / `coat_roughness`: `0.3–1.0` / `0.04–0.12` only for lacquered or dual-shot clear plastic housings.
4. If a micro-bump or roughness texture is supplied, wire it with `scenesmith.connect_texture` (`color_space: "Non-Color"`).
5. Assign via `scenesmith.assign_material` and validate with `scenesmith.inspect_node_tree`.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — verify target object and existing slots.
- `scenesmith.create_material` (`preset: "PLASTIC"`) / `scenesmith.configure_principled` — dial polymer finish.
- `scenesmith.connect_texture` — optional `Non-Color` micro-roughness/normal map.
- `scenesmith.assign_material` / `scenesmith.inspect_node_tree` — assign and verify graph.

## Safety and rollback
- Keep `base_color` realistic (avoid pure `[1, 1, 1]` > `0.85` white or `[0, 0, 0]` pure black which clips lighting or kills shadow detail).
- **Failure modes:** Leaving `metallic > 0` makes plastic look metallic; setting `roughness = 0.0` produces unrealistic CG perfection instead of molded plastic.

## Validation checklist
- [ ] `metallic` is `0.0` and `ior` is in `1.42..1.58`.
- [ ] `roughness` matches the requested finish (`glossy` / `ABS` / `matte` / `rubber`).
- [ ] `scenesmith.inspect_node_tree` confirms `output_connected: true`.

## Example request
"Give `Controller_Shell` a satin dark charcoal ABS plastic material (`roughness: 0.34`, `ior: 1.49`)."

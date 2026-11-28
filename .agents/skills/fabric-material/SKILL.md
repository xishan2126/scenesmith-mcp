---
name: fabric-material
description: Build cloth, upholstery, velvet, denim, and woven fabric materials using SceneSmith's FABRIC preset, calibrated sheen/roughness, and optional weave maps. Use for garments, furniture, and soft goods.
---

## When to use
Use this skill for woven textiles, velvet, wool, canvas, linen, or upholstered furniture. Do not use for hard plastics (`plastic-material`) or smooth leather/vinyl without cloth sheen (`principled-material-builder`).

## Required inputs
- Target object name(s), fabric type (cotton, wool, velvet, denim, canvas), and base color or local weave/normal texture paths.
- Target UV readiness (required if using woven image textures).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect target object(s) via `scenesmith.inspect_object`. If image weave maps are provided, verify UVs via `scenesmith.audit_uvs`.
2. Create the textile material via `scenesmith.create_material` (`preset: "FABRIC"`).
3. Dial fabric response with `scenesmith.configure_principled`:
   - `metallic`: `0.0`
   - `roughness`: `0.70–0.95` (matte cotton/wool/canvas) or `0.55–0.75` (silk/synthetic blend)
   - `sheen_weight`: `0.35–0.85` (higher for velvet/microfiber fuzz grazing highlights, lower for crisp canvas)
   - `specular_ior_level`: `0.25–0.45` (fabrics scatter softly rather than having sharp dielectric speculars)
4. Connect any supplied weave `BASE_COLOR` (`sRGB`), `ROUGHNESS` (`Non-Color`), or `NORMAL` (`Non-Color`) maps via `scenesmith.connect_texture`. If multi-tint sheen color or micro-weave bump needs procedural nodes without images, guide the user in Shader Editor (`not_supported` in v0.1.0).
5. Assign via `scenesmith.assign_material` and validate with `scenesmith.inspect_node_tree`.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.audit_uvs` — inspect object and UV readiness.
- `scenesmith.create_material` (`preset: "FABRIC"`) / `scenesmith.configure_principled` — configure sheen and high roughness.
- `scenesmith.connect_texture` — wire weave albedo/roughness/normal maps.
- `scenesmith.assign_material` / `scenesmith.inspect_node_tree` — assign and inspect graph.

## Safety and rollback
- Verify UV scale (`texel-density-audit` or `uv-checker-audit`) when using tiled weave textures so fabric threads are not giant or microscopic.
- **Failure modes:** Low roughness (`< 0.4`) or high `specular_ior_level` makes fabric look like rubber or wet plastic; zero sheen flattens velvet/wool silhouettes.

## Validation checklist
- [ ] `metallic` is `0.0`, `roughness` is `>= 0.55`, and `sheen_weight` reflects fabric fuzz (`0.2..0.9`).
- [ ] Connected weave maps have valid UVs and accurate `sRGB`/`Non-Color` color spaces.
- [ ] `scenesmith.inspect_node_tree` confirms `output_connected: true`.

## Example request
"Build a warm charcoal wool upholstery material for `Sofa_Cushion` with subtle grazing sheen (`sheen_weight: 0.65`, `roughness: 0.85`)."

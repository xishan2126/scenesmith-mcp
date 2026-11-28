---
name: procedural-foliage
description: "Build leaf-card materials, color-variation and scatter Geometry Nodes templates, and polycount audits for procedural grass, shrubs, and canopies."
---

## When to use
Use this skill when generating foliage assets (grass tufts, shrubs, vines, tree canopies) with alpha-clipped leaf cards, per-instance tint variation, and scatter readiness for renders or game engines.

## Required inputs
- Foliage type (grass meadow, bush canopy, hanging vines) and target emitter ground mesh or branch proxy.
- Local leaf albedo/alpha/roughness texture paths (if using leaf cards) and target triangle budget per clump.
- Variation palette range (warm-green to olive-yellow hue/value shifts).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to verify node-group and texture tool limits.
2. Build or inspect the leaf card or grass blade prototype via `scenesmith.create_primitive` (`PLANE`) or `scenesmith.inspect_object`, verifying clean `0..1` UVs (`scenesmith.audit_uvs` or `scenesmith.unwrap_uvs`) and outward normals (`scenesmith.audit_mesh`).
3. Create the foliage shader via `scenesmith.create_material` (`PRINCIPLED`), configure leaf translucency/roughness (`roughness: 0.45–0.65`, `specular_ior_level: 0.35`) with `scenesmith.configure_principled`, and connect `BASE_COLOR`, `ALPHA` (`Non-Color`), and `NORMAL` textures via `scenesmith.connect_texture`.
4. Generate procedural templates via `scenesmith.create_node_group`:
   - `PBR_COLOR_VARIANT` for subtle hue/brightness variation across scattered clumps.
   - `SIMPLE_SCATTER_GN` for distributing grass/leaf cards on ground or canopy proxies.
   - `CURVE_TUBE_GN` for procedural stems, branches, or vines.
   Verify all three node groups with `scenesmith.inspect_node_tree`.
5. **Manual Foliage Assembly (`not_supported` in v0.1.0):** Attaching `Geometry Nodes` modifiers, painting vertex-group density masks, and configuring `Object Info` / `Align Rotation to Vector` normal alignment must be completed manually in Blender's Geometry Nodes editor and Weight Paint mode.
6. Run `scenesmith.validate_scene` (`GAME_EXPORT` or `RENDER_READY`) and save a checkpoint via `scenesmith.save_checkpoint`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Card & UV prep | `scenesmith.create_primitive`, `scenesmith.unwrap_uvs`, `scenesmith.audit_uvs` | Clean `0..1` leaf card UVs |
| Alpha & PBR shader | `scenesmith.create_material`, `scenesmith.configure_principled`, `scenesmith.connect_texture` | Bind `BASE_COLOR` + `ALPHA` leaf textures |
| Procedural templates | `scenesmith.create_node_group`, `scenesmith.inspect_node_tree` | `PBR_COLOR_VARIANT`, `SIMPLE_SCATTER_GN`, `CURVE_TUBE_GN` |
| Masking & attachment | Manual in Blender UI (`not_supported`) | Bind GN modifiers & weight-painted masks |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before scattering thousands of alpha cards—high alpha overdraw slows `CYCLES` transparent bounces and `EEVEE` shadow maps.
- Check `scenesmith.get_project_dependencies` so relative leaf texture paths don't break on export.
- **Failure modes:** `ALPHA` texture left in `sRGB` instead of `Non-Color`, missing `Realize Instances` before static game export, or dense alpha-card overlap exceeding Cycles transparent bounce limit (`default 8`).

## Validation checklist
- [ ] Leaf card prototype has clean `0..1` UVs and zero overlapping vertices (`scenesmith.audit_mesh`).
- [ ] `ALPHA` texture is wired with `Non-Color` color space and missing-dependency check passes.
- [ ] Generated `SIMPLE_SCATTER_GN` and `PBR_COLOR_VARIANT` node groups pass `scenesmith.inspect_node_tree`.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint` before high-density meadow scattering.

## Example request
"Prepare a grass-card material with `BASE_COLOR` and `ALPHA` textures, create `SIMPLE_SCATTER_GN` and `PBR_COLOR_VARIANT` node groups, and audit `Terrain_Meadow` before I scatter."

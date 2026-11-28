---
name: procedural-terrain
description: "Block out terrain grids, configure subdivision and decimation modifiers, and guide manual displacement sculpting/GN elevation in Blender."
---

## When to use
Use this skill when building ground planes, hills, rock beds, or modular terrain chunks with clean quad topology, LOD budgets, and material/lighting verification.

## Required inputs
- Terrain footprint (`width x length` in meters) and elevation scale.
- Target use case: high-detail Cycles render vs game-ready exported height mesh (triangle budget).
- Material/texture files (albedo/roughness/normal) if available locally.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to check scene units and modifier/export limits.
2. Create the terrain base via `scenesmith.create_primitive` (`PLANE` sized to exact footprint, e.g., `50 x 50 m`) or generate a `PROCEDURAL_GRID_GN` node group via `scenesmith.create_node_group` + `scenesmith.inspect_node_tree` for multi-segment procedural grid density.
3. Add a `SUBSURF` modifier (`SIMPLE` subdivision mode for flat grid division without corner rounding) via `scenesmith.add_modifier` and `scenesmith.configure_modifier` (keep viewport levels `<= 4` to stay responsive).
4. **Manual Displacement / Sculpting (`not_supported` in v0.1.0):** SceneSmith's typed modifier allowlist does not include `DISPLACE` modifiers, noise textures in Geometry Nodes displacement, or Sculpt brushes. Instruct the user to either attach `PROCEDURAL_GRID_GN` with a `Noise Texture -> Set Position (Z)` in Geometry Nodes or add a `Displace` modifier / sculpt terrain heights manually in Blender UI.
5. After terrain elevation is shaped, run `scenesmith.audit_mesh` and `scenesmith.recalculate_normals` (`outside`), add `DECIMATE` if needed for game triangle budgets, unwrap via `scenesmith.unwrap_uvs` (`SMART_PROJECT` or top-down projection) and `scenesmith.pack_uvs`, and connect PBR ground textures via `scenesmith.connect_texture`.
6. Validate with `scenesmith.validate_scene` and save a checkpoint via `scenesmith.save_checkpoint`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Base & grid template | `scenesmith.create_primitive`, `scenesmith.create_node_group` | `PLANE` or `PROCEDURAL_GRID_GN` |
| Subdivision / LOD | `scenesmith.add_modifier`, `scenesmith.configure_modifier` | `SUBSURF` (Simple) and optional `DECIMATE` |
| Height displacement | Manual in Blender UI (`not_supported`) | Sculpt or GN/Displace modifier for Z relief |
| Mesh, UV & PBR | `scenesmith.audit_mesh`, `scenesmith.unwrap_uvs`, `scenesmith.connect_texture` | Verify normals, UVs, and ground shaders |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before raising `SUBSURF` above level `4` or applying modifiers (`scenesmith.apply_modifier` requires dry-run + `confirm_token`).
- Never apply dense terrain subdivision before verifying triangle budget with `scenesmith.inspect_object`.
- **Failure modes:** `SUBSURF` in `CATMULL_CLARK` mode shrinking square terrain borders inward, extreme Z displacement stretching cliff UVs without triplanar/remapped UVs, or excessive polycount stalling exports.

## Validation checklist
- [ ] Terrain footprint and metric scale match scene specifications.
- [ ] `scenesmith.audit_mesh` reports outward normals and zero degenerate faces.
- [ ] UVs pass `scenesmith.audit_uvs` without missing layers.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint` prior to baking displacement or exporting.

## Example request
"Set up a 40 m x 40 m subdivided terrain base with `PROCEDURAL_GRID_GN`, a clay-rock PBR material, and tell me what to wire for noise height relief."

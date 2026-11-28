---
name: geometry-node-scatter
description: "Prepare emitter surfaces, create SceneSmith's SIMPLE_SCATTER_GN node group template, and audit scatter density, scale, and bounds."
---

## When to use
Use this skill when scattering pebbles, rocks, props, or surface debris across a terrain or ground mesh using SceneSmith's built-in scatter Geometry Nodes template and preflight checks.

## Required inputs
- Emitter surface object name (must have valid scale and clean normals) and instance object or collection to scatter.
- Target density/count range, random scale bounds (e.g., `0.7–1.3`), and random Z-rotation preference.

## Workflow
1. Run `scenesmith.ping` and `scenesmith.get_capabilities` to confirm `create_node_group` support (`SIMPLE_SCATTER_GN`) and modifier limits.
2. Inspect both the emitter mesh and the scattered source prop via `scenesmith.inspect_object` and `scenesmith.audit_mesh`. Verify transforms have uniform positive scale (`(1, 1, 1)` preferred) and check emitter face area so density values don't spawn millions of instances.
3. Fix inverted emitter normals if needed with `scenesmith.recalculate_normals` (`outside`), because inverted normals flip scattered instances upside down.
4. Create the scatter Geometry Nodes template via `scenesmith.create_node_group` (`SIMPLE_SCATTER_GN`) and inspect its exposed inputs and links with `scenesmith.inspect_node_tree`.
5. **Manual Attachment & Custom Tuning (`not_supported` in v0.1.0):** SceneSmith's `add_modifier` supports standard mesh modifiers (`BEVEL`, `SUBSURF`, `SOLIDIFY`, `ARRAY`, `MIRROR`, `WEIGHTED_NORMAL`, `BOOLEAN`, `DECIMATE`, `TRIANGULATE`) and does not assign a Geometry Nodes (`NODES`) modifier or edit arbitrary node socket values directly. Instruct the user to add a `Geometry Nodes` modifier on the emitter in Blender UI, pick the generated `SIMPLE_SCATTER_GN` node group, link the target instance/collection, and set conservative `Density Max` (`1–20 / m²` depending on asset size) before increasing counts.
6. Run `scenesmith.validate_scene` (`GENERAL`) and save a checkpoint via `scenesmith.save_checkpoint`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Emitter & prop audit | `scenesmith.inspect_object`, `scenesmith.audit_mesh`, `scenesmith.recalculate_normals` | Check scale, area, and outward normals |
| Create scatter template | `scenesmith.create_node_group`, `scenesmith.inspect_node_tree` | Generate and verify `SIMPLE_SCATTER_GN` |
| Modifier attach & bind | Manual in Blender UI (`not_supported`) | Attach `Geometry Nodes` modifier & set density |
| Safety checkpoint | `scenesmith.validate_scene`, `scenesmith.save_checkpoint` | Guard memory before high-density scatter |

## Safety and rollback
- Always save a checkpoint via `scenesmith.save_checkpoint` before increasing scatter density or realizing instances; excessive density on large terrains (`> 100 m²`) can freeze Blender.
- Never scatter un-decimated high-poly hero meshes (`> 50k` tris) without checking polycount first via `scenesmith.inspect_object`.
- **Failure modes:** Unapplied non-uniform scale stretching scattered props, inverted emitter normals placing rocks underneath the ground, or density entered as per-cm² instead of per-m² causing memory exhaustion.

## Validation checklist
- [ ] Emitter mesh passes `scenesmith.audit_mesh` with outward-facing normals and clean scale.
- [ ] `SIMPLE_SCATTER_GN` exists and passes `scenesmith.inspect_node_tree` with connected outputs.
- [ ] Instance source polycount is bounded for safe instancing.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint` prior to dense viewport preview.

## Example request
"Audit `Ground_Plane` and `Pebble_01`, create a `SIMPLE_SCATTER_GN` node group, and tell me the safe density range to bind in Blender."

---
name: geometry-node-instancing
description: "Set up instancing-ready geometry groups, lightweight proxy primitives, and node-tree audits for memory-efficient scene repetition."
---

## When to use
Use this skill when populating large scenes with repeated assets (props, streetlights, crates, rocks) via linked duplicates or Geometry Nodes instancing without bloating memory or breaking exports.

## Required inputs
- Source asset object(s) or collection name and target placement/scatter surface.
- Target destination format: Cycles/EEVEE render only, or game-engine export (`GLTF`/`FBX`/`USD`).
- Instance count budget and orientation/variation requirements.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to establish polycount and tool constraints.
2. Inspect each candidate instance asset via `scenesmith.inspect_object` and `scenesmith.audit_mesh` to ensure clean origin placement (pivot at base `Z = 0` for ground props), positive uniform scale, and reasonable triangle counts.
3. For deterministic placed instances (lamps, columns, crates), use `scenesmith.duplicate_object` with `linked=True` so mesh datablocks are shared in memory, then position/rotate via `scenesmith.transform_object` and organize into an `Instances` collection via `scenesmith.organize_collections` (dry-run + `confirm_token`).
4. For procedural Geometry Nodes instancing, generate `SIMPLE_SCATTER_GN` or `PROCEDURAL_GRID_GN` via `scenesmith.create_node_group` and verify sockets with `scenesmith.inspect_node_tree`. Guide the user to attach the `Geometry Nodes` modifier in Blender UI (`not_supported` via `add_modifier`) and keep `Realize Instances` **off** for Cycles/USD memory efficiency—or **on** only right before `GLTF`/`STL` export if instances aren't exported natively.
5. Run `scenesmith.validate_scene` (`GAME_EXPORT` or `RENDER_READY`) to verify instanced objects and material links.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Prototype audit | `scenesmith.inspect_object`, `scenesmith.audit_mesh` | Check origin pivot and triangle budget |
| Linked instancing | `scenesmith.duplicate_object`, `scenesmith.transform_object` | Set `linked=True` to share mesh data |
| Procedural template | `scenesmith.create_node_group`, `scenesmith.inspect_node_tree` | `SIMPLE_SCATTER_GN` / `PROCEDURAL_GRID_GN` |
| Collection & audit | `scenesmith.organize_collections`, `scenesmith.validate_scene` | Dry-run + `confirm_token`; check export readiness |

## Safety and rollback
- Save a `.blend` checkpoint with `scenesmith.save_checkpoint` before realizing Geometry Nodes instances or converting linked objects.
- Never duplicate objects with `linked=False` for dozens of identical props when shared mesh data suffices.
- **Failure modes:** Pivot floating above/below `Z = 0` causing sunk or hovering instances, `Realize Instances` left active on high-poly props crashing RAM, or unapplied rotation on prototype causing sideways instancing.

## Validation checklist
- [ ] Prototype mesh origin sits at the intended contact/pivot point (`Z = 0` for ground props).
- [ ] Placed repeats use `linked=True` in `scenesmith.duplicate_object` or stay non-realized in GN.
- [ ] Node group outputs verified cleanly via `scenesmith.inspect_node_tree`.
- [ ] `scenesmith.validate_scene` passes for the target render or export profile.

## Example request
"Audit `Street_Lamp` for instancing, place 6 linked copies along the plaza at 8 m intervals, and prepare a `SIMPLE_SCATTER_GN` group for surrounding bollards."

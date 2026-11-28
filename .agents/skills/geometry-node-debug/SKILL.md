---
name: geometry-node-debug
description: "Diagnose broken Geometry Nodes trees, disconnected Group Outputs, unapplied scale distortions, and missing source dependencies."
---

## When to use
Use this skill when a Geometry Nodes setup outputs empty geometry, explodes instance scales, flickers across frames, or fails export because modifier inputs or outputs are misconfigured.

## Required inputs
- Target object name carrying the Geometry Nodes modifier (and/or the Geometry Node group name).
- Observed symptom (invisible output, wrong scale/orientation, missing material, or slow viewport).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to confirm scene state and Blender version compatibility.
2. Inspect the host object via `scenesmith.inspect_object` to check:
   - Unapplied or negative scale (e.g., `(-1, 1, 1)` flips normals and skews instance spacing).
   - Modifier stack order (e.g., a `DECIMATE` or `BOOLEAN` stacked after Geometry Nodes may fail if instances aren't realized).
3. Inspect the Geometry Node tree directly using `scenesmith.inspect_node_tree` to report all nodes, links, exposed group inputs, and any missing or disconnected `Group Output` sockets.
4. Check all referenced instanced objects or collections via `scenesmith.list_objects` and `scenesmith.inspect_collections` to catch hidden, deleted, or origin-shifted source assets, and run `scenesmith.get_project_dependencies` if external caches or textures are involved.
5. Fix object-level issues SceneSmith controls directly: normalize object transforms (`scenesmith.transform_object`), repair source mesh normals (`scenesmith.recalculate_normals`), or restore missing materials (`scenesmith.assign_material`).
6. **Manual Node-Tree Repair (`not_supported` in v0.1.0):** SceneSmith inspects Geometry Node trees (`inspect_node_tree`) and creates its 4 built-in templates (`create_node_group`), but arbitrary internal node rewiring or modifier socket value editing is manual in Blender's Geometry Nodes Editor. Give the user an exact list of broken links, missing `Group Input` -> `Group Output` connections, or `Realize Instances` fixes to apply in Blender UI, then re-verify with `scenesmith.inspect_node_tree` and `scenesmith.validate_scene`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Host & scale check | `scenesmith.inspect_object` | Spot non-uniform/negative scale & modifier stack |
| Node tree diagnostics | `scenesmith.inspect_node_tree` | Find disconnected outputs & unlinked sockets |
| Source & dependency audit | `scenesmith.list_objects`, `scenesmith.inspect_collections`, `scenesmith.get_project_dependencies` | Verify instanced targets exist & aren't empty |
| Rewiring internal nodes | Manual in Blender UI (`not_supported`) | Connect `Group Output` / `Realize Instances` |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before deleting orphaned modifiers or realizing instances.
- Never apply a broken modifier (`scenesmith.apply_modifier`) to "bake away" an empty output—applying an empty Geometry Nodes output deletes all mesh vertices permanently.
- **Failure modes:** `Group Output` disconnected from `Geometry` socket, `Collection Info` missing `Separate Children` / `Reset Children` causing huge offsets, or `Realize Instances` omitted before `GLTF`/`STL` export.

## Validation checklist
- [ ] `scenesmith.inspect_node_tree` shows an intact link path into `Group Output`.
- [ ] Host object and source instance objects have positive, uniform transforms (`(1, 1, 1)`).
- [ ] Source collection/objects are present and valid in `scenesmith.list_objects`.
- [ ] Re-inspection via `scenesmith.validate_scene` passes without empty-mesh warnings.

## Example request
"Diagnose why `Fence_Generator` outputs zero geometry—inspect its node tree, transforms, and source collection."

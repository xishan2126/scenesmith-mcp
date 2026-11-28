---
name: weight-paint-audit
description: "Audit rigged meshes for modifier stack order, unapplied transforms, and mesh defects, while guiding manual Weight Paint fixes in Blender."
---

## When to use
Use this skill when skinned meshes pinch, tear at joints, lag behind bones, or fail game-engine bone-weight limits during rigging QA.

## Required inputs
- Skinned mesh object name and parent `ARMATURE` object name.
- Target engine constraint if exporting (e.g., max `4` bone influences per vertex for `GLTF`/`FBX` real-time engines).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary`.
2. Inspect both the skinned mesh and its armature via `scenesmith.inspect_object` and `scenesmith.list_objects` (`type_filter="ARMATURE"`):
   - Check the mesh's **modifier stack order**: `ARMATURE` should normally sit *above* `SUBSURF` and `WEIGHTED_NORMAL` (and *below* `MIRROR` only if vertex groups mirror cleanly with `.L`/`.R` suffixes).
   - Check for unapplied non-uniform scale or unzeroed rotations on either mesh or armature.
3. Run `scenesmith.audit_mesh` on the skinned mesh to identify disconnected floating islands (buttons, buckles, eyes), loose vertices, or overlapping vertices that commonly receive stray weights from adjacent limbs.
4. Run `scenesmith.validate_scene` (`GAME_EXPORT`) to catch object-level export blockers before testing skinning.
5. **Manual Weight Inspection & Painting (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not read or edit per-vertex group weights (`VertexGroup` arrays), run `Normalize All`, `Limit Total`, or control Weight Paint brushes. Provide exact Blender UI troubleshooting steps: enter `Weight Paint` (`Ctrl+Tab`) with `Auto Normalize` enabled, inspect zero-weight or stray vertices via `Weights -> Normalize All` and `Weights -> Limit Total (4)` for game export, and paint smooth falloffs across elbow/knee/shoulder loops.
6. Save a checkpoint via `scenesmith.save_checkpoint` before testing extreme joint rotations.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Modifier & transform check | `scenesmith.inspect_object`, `scenesmith.list_objects` | Verify `ARMATURE` stack order & scale |
| Island & defect audit | `scenesmith.audit_mesh` | Spot loose verts/islands causing weight tears |
| Export preflight | `scenesmith.validate_scene` | `GAME_EXPORT` checks before skinning sign-off |
| Weight editing & limits | Manual in Blender UI (`not_supported`) | `Normalize All`, `Limit Total (4)`, `Weight Paint` |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before running destructive `merge_vertices` or `apply_modifier` operations on an already weighted mesh.
- Never run `scenesmith.recalculate_normals` or `merge_vertices` blindly if custom split normals or shape-key vertex order must stay frozen.
- **Failure modes:** `SUBSURF` placed *above* `ARMATURE` hurting FPS and stretching cages, floating accessories left unweighted (`0.0` total weight) hovering behind the character, or `> 4` influences per vertex silently dropped by `GLTF`/`Unity`/`Unreal`.

## Validation checklist
- [ ] `scenesmith.inspect_object` confirms `ARMATURE` modifier order and `(1, 1, 1)` scale on mesh and rig.
- [ ] `scenesmith.audit_mesh` shows zero loose vertices or unintended disconnected geometry.
- [ ] Manual weight checks (`Normalize All`, `Limit Total` if game-bound) are clearly specified.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint`.

## Example request
"Audit `Mech_Pilot_Body` and `Pilot_Rig` before FBX export—check modifier stack order, loose mesh islands, and list the Weight Paint cleanup steps."

---
name: armature-blockout
description: "Prepare character or mechanical meshes for rigging via scale, symmetry, and topology audits, and guide manual armature creation in Blender."
---

## When to use
Use this skill before rigging a character, creature, or articulated prop to guarantee clean mesh symmetry, zeroed transforms, and a structured bone-placement plan.

## Required inputs
- Target mesh object name(s) and asset type (biped, quadruped, mechanical hinge rig, or facial proxy).
- Target engine/pipeline (Blender-only render vs `FBX`/`GLTF` game export with root bone conventions).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to confirm metric units (`1.0 m`) and scene structure.
2. Inspect the mesh via `scenesmith.inspect_object` and `scenesmith.audit_mesh`:
   - Confirm world scale is `(1, 1, 1)` and forward orientation matches `-Y` (Blender standard) or target engine spec.
   - Check for loose vertices, non-manifold edges, or unapplied `MIRROR` modifiers—Automatic Weights (`Bone Heat`) frequently fails on non-manifold meshes or overlapping vertices!
3. Clean pre-rig mesh issues via SceneSmith: fix inverted normals (`scenesmith.recalculate_normals`), merge duplicate seam vertices (`scenesmith.merge_vertices` with dry-run + `confirm_token`), and apply structural `MIRROR` modifiers (`scenesmith.apply_modifier` with dry-run + `confirm_token`) if asymmetric pose rigging is next.
4. Save a clean pre-rig `.blend` checkpoint via `scenesmith.save_checkpoint`.
5. **Manual Armature Creation (`not_supported` in v0.1.0):** SceneSmith's typed tool catalog does not create `ARMATURE` objects, add/extrude bones, adjust bone roll, or execute `Parent With Automatic Weights`. Guide the user clearly through Blender UI steps: `Shift+A -> Armature`, align joints in `Edit Mode` (`X-Axis Mirror` enabled for symmetric limbs), verify bone rolls (`Ctrl+N -> Global +Y/+Z`), and bind mesh with `Ctrl+P -> With Automatic Weights`.
6. After the user finishes the rig blockout, inspect the resulting `ARMATURE` and modifier binding using `scenesmith.list_objects` (`type_filter="ARMATURE"`), `scenesmith.inspect_object`, and `scenesmith.validate_scene` (`GAME_EXPORT` or `GENERAL`).

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Transform & topology preflight | `scenesmith.inspect_object`, `scenesmith.audit_mesh` | Catch non-manifold/loose verts before binding |
| Pre-rig mesh cleanup | `scenesmith.recalculate_normals`, `scenesmith.merge_vertices`, `scenesmith.apply_modifier` | Dry-run + `confirm_token` for destructive ops |
| Armature & bone creation | Manual in Blender UI (`not_supported`) | Create bones, set bone rolls, parent mesh |
| Post-rig audit | `scenesmith.list_objects`, `scenesmith.inspect_object`, `scenesmith.validate_scene` | Confirm `ARMATURE` object & modifier order |

## Safety and rollback
- Always save a `.blend` checkpoint via `scenesmith.save_checkpoint` before applying `MIRROR` modifiers or binding weights.
- Never apply an `ARMATURE` modifier via `scenesmith.apply_modifier` unless intentionally freezing a posed static prop—applying destroys all skinning!
- **Failure modes:** Non-manifold seams causing `Bone Heat Weighting: failed to find solution`, unapplied non-uniform scale skewing bone rotations, or inconsistent bone rolls twisting elbows/knees.

## Validation checklist
- [ ] Mesh passes `scenesmith.audit_mesh` with zero loose vertices and clean outward normals.
- [ ] Mesh scale is `(1, 1, 1)` and structural symmetry modifiers are resolved prior to weighting.
- [ ] Pre-rig checkpoint saved via `scenesmith.save_checkpoint`.
- [ ] Post-rig check via `scenesmith.list_objects` confirms the `ARMATURE` object and modifier stack exist.

## Example request
"Prepare `Stylized_Knight_Mesh` for bipedal rigging—audit topology, merge mirror seam vertices, save a checkpoint, and outline the bone roll and joint plan."

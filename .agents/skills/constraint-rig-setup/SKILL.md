---
name: constraint-rig-setup
description: "Prepare target objects, clean transforms, and Track To camera constraints via SceneSmith while guiding manual Blender object/bone constraints."
---

## When to use
Use this skill when setting up mechanical linkages, aim targets, parent-child rigs, or path followers where SceneSmith prepares clean transforms/targets and clearly delineates manual Blender constraint setup.

## Required inputs
- Constrained object(s) and target/driver object(s) with intended relationship (`Track To`, `Copy Location`, `Copy Rotation`, `Limit Distance`, `Follow Path`, `Child Of`).
- Target world axis orientation (`+Y`, `-Z`, etc.) and rest-pose transforms.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to confirm typed tool coverage.
2. Inspect all participating objects via `scenesmith.inspect_object` and `scenesmith.list_objects` to verify:
   - Clean rest transforms and matching scales (`(1, 1, 1)` preferred—skewed parent scale shears constrained children!).
   - Proper origin locations at pivot/hinge points.
3. For camera aiming, configure `Track To` directly via `scenesmith.create_camera` targeting the focus object. Create simple geometric proxy targets (`CUBE`, `UV_SPHERE`) if needed via `scenesmith.create_primitive`, position them with `scenesmith.transform_object`, and group helper controls into a `Rig_Controls` collection via `scenesmith.organize_collections` (dry-run + `confirm_token`).
4. **Manual Constraint Wiring (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not provide typed tools to add, configure, or inspect general Object or Bone constraints (`Copy Transforms`, `Limit Rotation`, `Damped Track`, `Follow Path`, `Child Of`, `Locked Track`, `Transformation`) or create `Empty` control objects. Instruct the user clearly on exact Blender UI steps (`Object Properties -> Constraints -> Add Object Constraint`), specifying exact `Target`, `Track Axis`, `Up Axis`, `Space` (`World` vs `Local`), and `Influence` (`0.0–1.0`) values so no flipping or cyclic dependency occurs.
5. Save a checkpoint via `scenesmith.save_checkpoint` and run `scenesmith.validate_scene` (`GENERAL`).

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Transform & pivot audit | `scenesmith.inspect_object`, `scenesmith.list_objects` | Verify scale `(1,1,1)` & pivot placement |
| Camera Track To & proxies | `scenesmith.create_camera`, `scenesmith.create_primitive`, `scenesmith.transform_object` | Built-in `Track To` on cameras + target placement |
| Collection isolation | `scenesmith.organize_collections` | Separate `Rig_Controls` (dry-run + `confirm_token`) |
| Object/bone constraints | Manual in Blender UI (`not_supported`) | Add `Copy/Limit/Follow Path` constraints manually |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before wiring parent/constraint hierarchies so cyclic dependencies can be undone cleanly.
- Never wire mutual constraints (`A -> B` and `B -> A`)—Blender dependency cycles cause 1-frame evaluation lag and jitter.
- **Failure modes:** Non-uniform scale on target/parent shearing constrained objects, gimbal flip on `Track To` when target passes straight overhead (`Up Axis` aligns with `Track Axis`), or `Local` vs `World` space mismatch.

## Validation checklist
- [ ] All participating objects inspected via `scenesmith.inspect_object` have clean positive scale.
- [ ] Helper controls reside in a dedicated `Rig_Controls` collection.
- [ ] Exact manual Blender constraint settings (`Track Axis`, `Up`, `Space`, `Influence`) are specified with zero dependency cycles.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint`.

## Example request
"Audit `Spotlight_Head` and `Target_Marker` transforms and give me the exact manual Blender `Damped Track` / `Limit Rotation` settings to build a stage light rig."

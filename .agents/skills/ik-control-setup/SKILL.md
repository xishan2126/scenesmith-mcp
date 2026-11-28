---
name: ik-control-setup
description: "Verify rig objects, rest transforms, and checkpoint safety before guiding manual Inverse Kinematics (IK) bone chains and pole targets in Blender."
---

## When to use
Use this skill when adding limb IK (feet planted on ground, hands gripping props, mechanical piston arms) and you want clean rig preflight plus exact IK chain and pole-angle instructions.

## Required inputs
- Armature object name and target limb bone names (e.g., `Thigh.L -> Shin.L -> Foot.L`, `UpperArm.L -> Forearm.L -> Hand.L`).
- Desired IK chain length (`2` for standard knee/elbow) and whether foot-roll or pole target controls are needed.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to verify session state and tool boundaries.
2. Inspect the armature and linked character mesh via `scenesmith.list_objects` (`type_filter="ARMATURE"`) and `scenesmith.inspect_object` to verify clean world transforms (`scale: (1, 1, 1)`), naming, and collection structure.
3. Create optional geometric foot/hand prop placement markers (`CUBE` or `UV_SPHERE`) via `scenesmith.create_primitive` if floor contact height (`Z = 0`) needs visual reference, and isolate helper props into a `Rig_Helpers` collection via `scenesmith.organize_collections` (dry-run + `confirm_token`).
4. Save a clean pre-IK checkpoint via `scenesmith.save_checkpoint` so rest poses aren't corrupted if bone parenting mistakes happen.
5. **Manual IK Setup (`not_supported` in v0.1.0):** SceneSmith v0.1.0 cannot enter `Edit Mode` or `Pose Mode` on an armature, unparent IK control bones, or add `Inverse Kinematics` bone constraints. Provide exact Blender UI instructions:
   - In Armature `Edit Mode`, unparent `IK_Target` and `IK_Pole` bones from the deform chain (`Alt+P -> Clear Parent`) and ensure a subtle pre-bend (`2°–5°`) at the knee/elbow so the IK solver never locks straight.
   - In `Pose Mode`, select the shin/forearm bone, add `Bone Constraint -> Inverse Kinematics`, set `Target` to the armature, `Bone` to `IK_Target`, `Pole Target` to `IK_Pole`, `Chain Length = 2`, and tune `Pole Angle` (`-90°`, `0°`, `+90°`, or `180°`) until the limb rests identically to the non-IK pose.
6. Run `scenesmith.validate_scene` (`GENERAL` or `GAME_EXPORT`) after setup to confirm clean scene state.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Rig & scale check | `scenesmith.list_objects`, `scenesmith.inspect_object` | Verify armature object & `(1,1,1)` scale |
| Ground markers | `scenesmith.create_primitive`, `scenesmith.organize_collections` | Optional `Z = 0` reference markers |
| Checkpoint guard | `scenesmith.save_checkpoint` | Protect rest pose before bone editing |
| IK constraints & poles | Manual in Blender UI (`not_supported`) | Edit/Pose Mode IK chain & `Pole Angle` |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before modifying bone parenting in Edit Mode.
- **Failure modes:** Leaving `IK_Target` parented to the shin/foot bone (instant infinite dependency loop jitter), perfectly straight 180° leg bones causing the knee to pop backward, or wrong `Pole Angle` twisting knees `90°` sideways on constraint enable.

## Validation checklist
- [ ] Armature and mesh share clean `(1, 1, 1)` scale verified via `scenesmith.inspect_object`.
- [ ] Pre-IK checkpoint saved via `scenesmith.save_checkpoint`.
- [ ] Manual IK instructions explicitly verify `Chain Length`, `Alt+P` unparented targets, pre-bend angle, and `Pole Angle` matching rest pose.
- [ ] `scenesmith.validate_scene` completes without scene warnings.

## Example request
"Check `Biped_Rig` object transforms, save a checkpoint, and give me exact manual IK and pole target settings for both legs and arms."

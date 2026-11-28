---
name: material-slot-cleanup
description: Audit objects for empty, duplicate, or unused material slots and guide safe consolidation or reassignment before export and handoff. Use during asset cleanup.
---

## When to use
Use this skill when meshes carry empty (`None`) material slots, redundant material assignments, or messy slot lists prior to glTF/FBX/USD export or scene handoff. Do not use to delete scene objects (`scene-cleanup-audit`).

## Required inputs
- Target object name(s) (or full scene scan) and intended material mapping.

## Workflow
1. Verify connectivity with `scenesmith.ping` and list scene objects via `scenesmith.list_objects`.
2. Inspect each target object via `scenesmith.inspect_object` to record every slot (`materials` array), noting `null` (empty) slots, duplicate material names (`.001`, `.002`), and unreferenced materials.
3. Run `scenesmith.validate_scene` (`profile: "GAME_EXPORT"` or `"HANDOFF"`) to surface slot/material warnings across the scene.
4. For empty or mismatched slots that should receive an existing valid material, update them cleanly using `scenesmith.assign_material` (`object_name`, `material_name`, `slot_index`).
5. **Manual slot-removal & purge note (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not remove material slots from an object or execute `bpy.data.orphans_purge` directly. List exact objects/slot indices to remove in `Properties -> Material -> '-' button` (in Object Mode) and instruct the user on `File -> Clean Up -> Unused Data-Blocks` after saving a checkpoint (`scenesmith.save_checkpoint`).

## Tool mapping
- `scenesmith.ping` / `scenesmith.list_objects` — enumerate scene objects.
- `scenesmith.inspect_object` — inspect per-object `materials` slot lists.
- `scenesmith.validate_scene` — detect empty slots and handoff warnings.
- `scenesmith.assign_material` — fill empty slots or consolidate slot assignments to a canonical material.
- `scenesmith.save_checkpoint` — save `.blend` checkpoint before manual slot removal/purge.

## Safety and rollback
- Always save a versioned checkpoint via `scenesmith.save_checkpoint` before advising a user to run `Unused Data-Blocks` purge, because unlinked backup materials will be permanently removed from the `.blend`.
- **Failure modes:** Removing a material slot in Edit Mode or shifting slot indices without checking per-face material indices can swap materials onto wrong faces.

## Validation checklist
- [ ] Every object's `materials` array has been audited via `scenesmith.inspect_object`.
- [ ] Intended slots are populated via `scenesmith.assign_material` with zero accidental `None` gaps.
- [ ] Manual slot deletion / orphan purge instructions preserve per-face slot assignments.

## Example request
"Audit all meshes in the scene for empty or `.001` duplicate material slots before I export to glTF."

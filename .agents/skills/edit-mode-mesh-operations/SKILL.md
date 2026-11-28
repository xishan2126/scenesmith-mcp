---
name: edit-mode-mesh-operations
description: Plan interactive Edit Mode operations (extrude, inset, loop cut, bridge) alongside SceneSmith preflight, modifiers, and post-edit mesh audits.
---

## When to use
Use this skill when a modeling task requires direct polygon/edge/vertex manipulation in Edit Mode—such as extruding panels, insetting faces, adding support loops, bridging edge loops, or sculpting silhouettes—before returning to Object Mode for modifier/UV automation.

## Required inputs
- Target `MESH` object name and specific geometric goal (e.g., recessed panel, bevel support loops, bridged handle).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the target mesh via `scenesmith.inspect_object` and `scenesmith.audit_mesh` to establish a clean baseline (`non_manifold_edges`, `loose_vertices`, `scale`).
2. Save a recovery checkpoint via `scenesmith.save_checkpoint` before manual Edit Mode edits.
3. Explicitly identify what is **automated** vs **`not_supported` in v1 typed tools**:
   - **Not supported via v1 tools:** Interactive Edit Mode modeling operators (`Extrude`, `Inset`, `Loop Cut / Ctrl+R`, `Bridge Edge Loops`, `Knife`, `Spin`, `Fill`, `Proportional Editing`, and vertex/edge/face selection). Never attempt to run raw Python or `bpy.ops.mesh` scripts.
   - **Automated by SceneSmith:** Pre-edit primitive/modifier setup (`create_primitive`, `add_modifier`), and post-edit cleanup/validation (`merge_vertices`, `recalculate_normals`, `audit_mesh`, `unwrap_uvs`, `validate_scene`).
4. Give the user concise, ordered Blender Edit Mode instructions tailored to their target object (including `Tab` to enter Edit Mode, exact hotkeys like `Ctrl+R`, `I`, `E`, and returning to Object Mode with `Tab` so the bridge isn't blocked by `BLENDER_BUSY` / Edit Mode).
5. Once the user confirms returning to Object Mode, run `scenesmith.audit_mesh`, `scenesmith.recalculate_normals`, and (if dry-run shows duplicates) `scenesmith.merge_vertices` (`distance: 0.0001`).

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — verify baseline transforms, dimensions, and modifier stack.
- `scenesmith.audit_mesh` — measure topology metrics before and after manual Edit Mode work.
- `scenesmith.save_checkpoint` — create a versioned `.blend` rollback point before manual edits.
- `scenesmith.merge_vertices` — preview and clean duplicate vertices introduced during Edit Mode.
- `scenesmith.recalculate_normals` — fix flipped normals caused by extrusions or bridges.

## Safety and rollback
- Always remind the user to switch back to **Object Mode** after manual edits; SceneSmith mesh/modifier tools call `ensure_object_mode()` or check busy state.
- `merge_vertices` requires dry-run review and `confirm_token` before committing.

## Validation checklist
- User completed Edit Mode changes and returned to Object Mode.
- Post-edit `audit_mesh` reports `non_manifold_edges: 0`, `loose_vertices: 0`, `loose_edges: 0`, and `degenerate_faces: 0` (unless intentional).
- Normals are verified consistent via `recalculate_normals` (`outside`).

## Example request
"I need to cut a recessed display screen and add support loops on `Console_Body`—walk me through the Edit Mode steps and then audit the mesh."

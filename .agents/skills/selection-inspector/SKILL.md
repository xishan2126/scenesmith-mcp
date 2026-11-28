---
name: selection-inspector
description: Inspect currently selected and active Blender objects to confirm exact names, transforms, and mesh readiness before editing.
---

## When to use
Use this skill whenever the user refers to "the selected object," "my active mesh," or "what I have highlighted in the viewport" instead of naming objects explicitly, or before running targeted modifiers, UVs, or exports on a selection.

## Required inputs
- Active Blender session with one or more objects selected in Object Mode (or an explicit fallback filter like `type_filter` if selection is empty).

## Workflow
1. Verify connectivity with `scenesmith.ping` and check scene mode/context via `scenesmith.get_scene_summary`.
2. Query `scenesmith.list_objects` with `selected_only: true` and `limit: 200` (increase `offset` if `total > 200`). Record which item has `active: true` and which have `selected: true`.
3. If `items` is empty, report clearly that nothing is selected and fall back to `scenesmith.list_objects` (`selected_only: false`) so the user can name targets.
4. For each selected target (or the active object first), call `scenesmith.inspect_object` to retrieve exact `location`, `rotation_euler_deg`, `scale`, `dimensions`, `modifiers`, `materials`, `data_users`, and `mesh_stats`.
5. Note any `BLENDER_BUSY` risk if the user left Blender in Edit/Sculpt Mode; SceneSmith mutating ops require Object Mode.
6. Summarize the selected/active objects with exact names and flags (e.g., non-unit scale, linked `data_users > 1`, missing UV layers) before proposing edits.

## Tool mapping
- `scenesmith.ping` — confirm bridge availability.
- `scenesmith.get_scene_summary` — check scene units and baseline context.
- `scenesmith.list_objects` — filter `selected_only=true` to list selected and active objects.
- `scenesmith.inspect_object` — pull transforms, modifiers, materials, and mesh/camera/light stats per selected object.

## Safety and rollback
- Strictly read-only; never alter selection or viewport mode.
- Note that selecting or deselecting objects in the viewport is `not_supported` via v1 typed tools; ask the user to adjust viewport selection if needed, or pass explicit object names to subsequent tools.
- Failure mode: if two objects share similar prefixes (`Cube`, `Cube.001`), always quote exact `name` strings from `list_objects`.

## Validation checklist
- Every selected object's exact `name`, `type`, and `active` flag are verified.
- Linked datablocks (`data_users > 1`) and non-unit scales are flagged prior to downstream modeling or UV operations.
- Empty selection is handled explicitly without guessing target names.

## Example request
"Check what I currently have selected in Blender and tell me their dimensions, modifiers, and whether any share mesh data."

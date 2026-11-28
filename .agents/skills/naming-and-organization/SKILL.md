---
name: naming-and-organization
description: Enforce deterministic object naming conventions and matching collection structure across a Blender scene using previewed batch renames.
---

## When to use
Use this skill when a scene contains generic Blender defaults (`Cube`, `Cube.001`, `Cylinder.003`, `Area.002`), inconsistent prefixes, or engine-specific naming requirements (such as `SM_` static meshes, `UCX_` collision proxies, or `LGT_` / `CAM_` prefixes).

## Required inputs
- Target naming convention (e.g., `SM_<Asset>_<Variant>`, `Cam_<Shot>`, `Lgt_<Role>`, or PascalCase/snake_case standard).
- Scope of objects (whole scene or specific collection).

## Workflow
1. Verify bridge connection with `scenesmith.ping` and inspect current structure with `scenesmith.inspect_collections`.
2. Paginate all relevant objects using `scenesmith.list_objects` (`limit: 200`, adjusting `offset` or filtering by `collection`/`type_filter`).
3. Inspect ambiguous objects with `scenesmith.inspect_object` (checking `dimensions`, `location`, `materials`, `light`, or `camera` fields) so new names accurately reflect each object's role.
4. Construct a deterministic `mapping` (`{current_name: new_name}`, max `100` entries per call) with zero name collisions. Note: Blender automatically appends `.001` if a target name already exists, so sequence swaps carefully or use unambiguous names.
5. Call `scenesmith.rename_objects` without `confirm_token` to produce the dry-run rename plan.
6. Present the full `from -> to` table to the user. Once approved, commit `scenesmith.rename_objects` with `confirm_token`.
7. If collection reorganization is also required, follow up with `scenesmith.organize_collections` (dry-run -> confirm).
8. Re-run `scenesmith.list_objects` to inspect `actual_name` values and confirm no `.001` collision suffixes appeared.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_collections` — inspect current collection hierarchy.
- `scenesmith.list_objects` — gather all object names, types, and collections.
- `scenesmith.inspect_object` — disambiguate identically named or generic objects before naming.
- `scenesmith.rename_objects` — dry-run and apply deterministic batch renames (`1..100` objects).
- `scenesmith.organize_collections` — align collection placement after renaming.

## Safety and rollback
- Save a versioned backup via `scenesmith.save_checkpoint` before large batch renames.
- `rename_objects` enforces dry-run + `confirm_token` (120s expiry).
- Note limitation: renaming underlying Mesh/Material/Collection datablocks (`mesh.name`, `mat.name`) is `not_supported` via `rename_objects`, which renames `bpy.data.objects` entries only; if datablock names must match for engine export, instruct the user to rename mesh data in Blender's Outliner/Properties panel.

## Validation checklist
- Dry-run rename mapping contains 1–100 unique target names per batch with no duplicates.
- Post-commit `list_objects` shows expected names with no unintended `.001` collision suffixes.
- Collection placement matches the new naming taxonomy.

## Example request
"Rename all generic `Cube.*` and `Cylinder.*` parts in the `Table_Asset` collection to clean `SM_Table_<Part>` names after showing me the mapping."

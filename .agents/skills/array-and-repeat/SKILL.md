---
name: array-and-repeat
description: Build repeating linear or stepped assemblies using Array modifiers or linked object duplicates with explicit transform offsets.
---

## When to use
Use this skill when creating fences, stairs, columns, rivets, vents, louvers, railway ties, or radial/linear repeated components—choosing between an `ARRAY` modifier or explicit `duplicate_object` + `transform_object` placement depending on offset needs.

## Required inputs
- Source `MESH` object name and desired instance count.
- Spacing/offset direction (relative bounding-box step, fixed world/local meters, or circular step).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the source object via `scenesmith.inspect_object` (`dimensions`, `scale`, `location`, `rotation_euler_deg`, `modifiers`).
2. Choose the right SceneSmith v1 strategy honestly:
   - **Strategy A — `ARRAY` modifier (`add_modifier` / `configure_modifier`):** Supports `count` (`1..100`), `use_relative_offset` (`bool`), and `use_constant_offset` (`bool`). **Important v1 boundary:** `relative_offset_displace`, `constant_offset_displace`, and `offset_object` (for radial arrays) are **not** in the v1 `ARRAY` allowlist (`not_supported` via `configure_modifier`). Thus, `ARRAY` works immediately for Blender's default `X = 1.0` relative step, and the user must type custom XYZ offset vectors or pick a Pivot Empty in Blender's Modifier Properties panel.
   - **Strategy B — Deterministic Linked Duplicates (`duplicate_object` + `transform_object`):** When exact X/Y/Z offsets, stepped Z stairs, or rotated radial placements are needed right now without manual modifier tweaking, use `scenesmith.duplicate_object` (`linked: true`, `offset: [dx, dy, dz]`) and `scenesmith.transform_object` (`mode: "OFFSET"`, `rotation_deg`, `location`).
3. Execute Strategy A or B cleanly into a dedicated collection (`scenesmith.organize_collections` if grouping many duplicates).
4. Inspect resulting count and placement via `scenesmith.list_objects` or `scenesmith.inspect_object`, and run `scenesmith.save_checkpoint` once layout is verified.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — read source `dimensions` (for relative spacing math) and `scale`.
- `scenesmith.add_modifier` / `scenesmith.configure_modifier` — add `ARRAY` (`count` `1..100`, `use_relative_offset`, `use_constant_offset`).
- `scenesmith.duplicate_object` — create linked or independent repeats with exact `[dx, dy, dz]` offset.
- `scenesmith.transform_object` — apply exact `OFFSET` translations or `rotation_deg` steps for radial/stair layouts.
- `scenesmith.organize_collections` — group repeated objects after dry-run confirmation.

## Safety and rollback
- Always prefer `linked: true` when duplicating identical repeated parts (`duplicate_object`) so mesh memory stays light and material edits propagate.
- Never claim `relative_offset_displace` or `offset_object` were set via `configure_modifier`; clearly distinguish Strategy A's manual offset fields from Strategy B's exact transform placement.

## Validation checklist
- `ARRAY` `count` is within `1..100` (or duplicates are cleanly named/organized).
- Repeating spacing matches `dimensions` cleanly without gaps or z-fighting overlap.
- Linked duplicates share `data_name` when geometry is identical.

## Example request
"Create a row of 12 fence pickets spaced 0.25m apart along +X from `Fence_Picket_01` using linked duplicates, or set up an Array modifier."

---
name: scene-cleanup-audit
description: Audit a Blender scene for orphan clutter, hidden helpers, unapplied transforms, and validation errors, then safely remove approved junk.
---

## When to use
Use this skill before final rendering, asset export, or client handoff to clear leftover test primitives, unused boolean cutters, duplicate lights, unapplied scales, or broken geometry warnings.

## Required inputs
- Target validation profile (`GENERAL`, `GAME_EXPORT`, `PRINT_3D`, `RENDER_READY`, or `HANDOFF`).
- Explicit user approval before deleting any objects or merging vertices.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect `scenesmith.get_scene_summary` for high-level warnings.
2. Run `scenesmith.validate_scene` with the requested `profile` (`GENERAL` by default) to gather structured `pass`/`warn`/`fail` findings (`EMPTY_SCENE`, `UNAPPLIED_SCALE`, `MISSING_ACTIVE_CAMERA`, `NO_LIGHTS`, etc.).
3. Enumerate objects via `scenesmith.list_objects` (`limit: 200`, paginating `offset`) and `scenesmith.inspect_collections` to flag likely clutter: `Cube*`, `Sphere*`, `Cutter*`, `Bool*`, hidden objects (`visible_viewport: false` or `visible_render: false`), and cameras/lights not needed for delivery.
4. For suspect meshes, run `scenesmith.audit_mesh` to catch zero-area/loose geometry or disconnected islands, and `scenesmith.get_project_dependencies` to spot missing external files.
5. Present a prioritized cleanup report separating:
   - Automated deletions via `scenesmith.delete_objects` (dry-run -> user confirmation -> `confirm_token`, max 100 names per call).
   - Manual Blender UI actions (`not_supported` via v1 tools): purging unused orphan datablocks (`File -> Clean Up -> Unused Data-Blocks`), applying transforms (`Ctrl+A -> All Transforms`), or deleting empty collections.
6. After user-approved deletions, re-run `scenesmith.validate_scene` and `scenesmith.save_checkpoint`.

## Tool mapping
- `scenesmith.ping` — verify bridge connectivity.
- `scenesmith.get_scene_summary` — check baseline counts and warnings.
- `scenesmith.validate_scene` — execute profile-based preflight checks.
- `scenesmith.list_objects` / `scenesmith.inspect_collections` — locate hidden, stray, or leftover helper objects.
- `scenesmith.audit_mesh` — verify geometry health on suspect meshes.
- `scenesmith.get_project_dependencies` — check missing image/library/font paths.
- `scenesmith.delete_objects` — dry-run and delete approved junk objects (`1..100` per batch).
- `scenesmith.save_checkpoint` — save a clean versioned `.blend` checkpoint.

## Safety and rollback
- Always call `scenesmith.save_checkpoint` before deleting objects.
- `delete_objects` strictly requires dry-run review and explicit user approval before passing `confirm_token`.
- Never fabricate purge/orphan-cleanup execution; clearly mark `File -> Clean Up` and `Apply Scale` (`Ctrl+A`) as manual Blender UI steps (`not_supported` in v1).

## Validation checklist
- `validate_scene` findings are reviewed and critical `fail` items resolved or documented.
- Every deleted object was explicitly listed in dry-run output and approved by the user.
- Post-cleanup `get_scene_summary` and `validate_scene` confirm reduced warnings and intact hero assets.

## Example request
"Audit this scene for leftover test objects, unapplied scales, and missing textures using the `HANDOFF` profile, and let me approve what gets deleted."

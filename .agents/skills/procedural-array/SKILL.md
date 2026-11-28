---
name: procedural-array
description: "Build linear or grid-based procedural object arrays using SceneSmith ARRAY modifiers or the PROCEDURAL_GRID_GN template."
---

## When to use
Use this skill when generating repeating architectural ribs, fence posts, tiles, bolts, or 2D/3D procedural grids cleanly without duplicating dozens of standalone objects prematurely.

## Required inputs
- Source mesh object name (and its exact dimensions for offset spacing).
- Array layout: 1D linear count (`2–200`), 2D grid (`NxM`), relative vs constant offset (`meters`), or merged seams (`merge_threshold`).
- Whether the array remains procedural or must be applied for export.

## Workflow
1. Run `scenesmith.ping` and `scenesmith.get_capabilities` to confirm `ARRAY` modifier options and `PROCEDURAL_GRID_GN` support.
2. Inspect the source object's dimensions, scale, and mesh health via `scenesmith.inspect_object` and `scenesmith.audit_mesh`. Non-uniform scale must be noted before setting relative or constant offsets.
3. For 1D or stacked multi-axis modifier arrays:
   - Add an `ARRAY` modifier via `scenesmith.add_modifier` (`ARRAY`), configuring `count` (`2–100`), `use_relative_offset` or `use_constant_offset`, and offset vector via `scenesmith.configure_modifier`.
   - Stack a second `ARRAY` modifier on an orthogonal axis (`Y` or `Z`) for 2D/3D grids.
   - If adjacent modular pieces share border vertices, enable vertex merging (`use_merge_vertices`) carefully with a tight threshold (`0.0001–0.001 m`).
4. For Geometry-Nodes-driven grids, generate the `PROCEDURAL_GRID_GN` template via `scenesmith.create_node_group` and verify its structure with `scenesmith.inspect_node_tree`; guide the user to attach it via a `Geometry Nodes` modifier in Blender UI (`not_supported` directly via `add_modifier`).
5. Only call `scenesmith.apply_modifier` (dry-run + `confirm_token`) if downstream export or mesh editing requires baked geometry; otherwise keep modifiers live.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Source inspection | `scenesmith.inspect_object`, `scenesmith.audit_mesh` | Verify dimensions and scale before spacing |
| Procedural array | `scenesmith.add_modifier`, `scenesmith.configure_modifier` | Typed `ARRAY` modifier(s) with offset/count |
| GN grid alternative | `scenesmith.create_node_group`, `scenesmith.inspect_node_tree` | `PROCEDURAL_GRID_GN` (manual modifier attach) |
| Bake if needed | `scenesmith.apply_modifier`, `scenesmith.save_checkpoint` | Dry-run + `confirm_token` before baking |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before baking high-count arrays with `scenesmith.apply_modifier`.
- Review vertex explosion count in `apply_modifier` dry-run preview; never apply counts above safe engine budgets without user confirmation.
- **Failure modes:** Relative offset `(1.0, 0, 0)` leaving gaps due to stray loose vertices extending the bounding box, overlapping Z-fighting when offset is `0`, or unapplied scale skewing constant offsets.

## Validation checklist
- [ ] Source mesh passes `scenesmith.audit_mesh` without stray loose vertices distorting bounds.
- [ ] Array spacing matches target gap or exact seam distance.
- [ ] Modifiers remain non-destructive unless export/bake requires `scenesmith.apply_modifier`.
- [ ] `scenesmith.validate_scene` (`GENERAL`) completes with zero warnings on the arrayed asset.

## Example request
"Create a 12-post wooden fence run from `Fence_Post` spaced every 2.0 meters along +X using a non-destructive ARRAY modifier."

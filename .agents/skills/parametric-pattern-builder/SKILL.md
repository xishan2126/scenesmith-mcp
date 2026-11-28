---
name: parametric-pattern-builder
description: "Build tileable geometric patterns and modular lattice grids using SceneSmith PROCEDURAL_GRID_GN, ARRAY, and MIRROR workflows."
---

## When to use
Use this skill when generating repeating architectural facades, perforated screens, floor tiles, or parametric grid patterns with clean symmetry and controlled polycounts.

## Required inputs
- Base module dimensions (`width`, `depth`, `height` in meters) or target grid span (`rows x cols`).
- Pattern type: modifier-driven modular tile (`MIRROR` + `ARRAY`) or Geometry Nodes grid (`PROCEDURAL_GRID_GN`).
- Material/color variation preference (single material or `PBR_COLOR_VARIANT`).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to confirm active units and available modifier/node templates.
2. Build or inspect the seed tile primitive via `scenesmith.create_primitive` or `scenesmith.inspect_object`, checking symmetry and exact bounding dimensions so seamless tiling has zero hairline gaps.
3. For symmetric/tiled modifier patterns:
   - Add `MIRROR` (`scenesmith.add_modifier`) across X/Y axes with clipping/merge thresholds (`0.0001–0.001 m`) tuned via `scenesmith.configure_modifier`.
   - Add two orthogonal `ARRAY` modifiers (`X` then `Y`) with exact constant or `1.0` relative offsets and optional `BEVEL` / `SOLIDIFY` finish.
4. For Geometry Nodes grid generation, call `scenesmith.create_node_group` (`PROCEDURAL_GRID_GN`)—and optionally `PBR_COLOR_VARIANT` if per-tile color variation is desired—then inspect exposed group inputs via `scenesmith.inspect_node_tree`. Note that attaching the `Geometry Nodes` modifier and wiring custom math/noise sockets beyond the template requires manual editing in Blender's Geometry Nodes editor (`not_supported` via v1 typed tools).
5. Run `scenesmith.audit_mesh` on the base tile and `scenesmith.validate_scene` (`GENERAL`) to confirm manifoldness and valid shading.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Seed tile & bounds | `scenesmith.create_primitive`, `scenesmith.inspect_object`, `scenesmith.audit_mesh` | Exact dimensions prevent tile seams |
| Modifier pattern | `scenesmith.add_modifier`, `scenesmith.configure_modifier` | `MIRROR`, `ARRAY`, `SOLIDIFY`, `BEVEL` |
| GN pattern template | `scenesmith.create_node_group`, `scenesmith.inspect_node_tree` | `PROCEDURAL_GRID_GN` & `PBR_COLOR_VARIANT` |
| Custom socket math | Manual in Blender UI (`not_supported`) | Attach GN modifier & tweak custom expressions |

## Safety and rollback
- Save a checkpoint via `scenesmith.save_checkpoint` before applying `ARRAY`/`MIRROR` stacks (`scenesmith.apply_modifier` requires dry-run + `confirm_token`).
- Keep grid subdivisions and bevel segments modest (`segments: 1–3`, grid `< 100x100`) to avoid multi-million-poly freezes.
- **Failure modes:** Floating-point offset drift causing overlapping or gapped tiles, `merge_vertices` threshold too high collapsing narrow pattern details, or non-uniform scale breaking `BEVEL` width symmetry.

## Validation checklist
- [ ] Base tile has exact modular dimensions and clean `scenesmith.audit_mesh` result.
- [ ] `MIRROR`/`ARRAY` or `PROCEDURAL_GRID_GN` tree is verified via `scenesmith.inspect_node_tree`.
- [ ] No overlapping coplanar faces (Z-fighting) at tile seams.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint` before any destructive modifier application.

## Example request
"Build a 6x8 parametric ceiling coffer grid from a 0.6 m x 0.6 m beveled tile using `MIRROR` + `ARRAY` and generate a `PBR_COLOR_VARIANT` shader group."

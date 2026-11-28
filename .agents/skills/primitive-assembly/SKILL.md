---
name: primitive-assembly
description: Construct clean multi-part mechanical or architectural props by combining typed primitives, exact transforms, duplication, and modifier stacks.
---

## When to use
Use this skill when building structured assets (furniture, crates, pillars, railings, pedestals, simple hard-surface props) directly from parametric primitives, transforms, and non-destructive modifiers without needing organic sculpting.

## Required inputs
- Part breakdown with exact dimensions (meters), positions, rotations, and symmetry/repetition rules.
- Target collection name and naming prefix.

## Workflow
1. Verify connectivity with `scenesmith.ping` and confirm metric units via `scenesmith.get_scene_summary`.
2. Check existing names with `scenesmith.list_objects` to avoid unintended `.001` suffixes.
3. Build each distinct component using `scenesmith.create_primitive`:
   - Choose `CUBE` or `PLANE` for boxy/flat parts, `CYLINDER` (`segments` 12–64) for shafts/pipes/legs, `CONE` for tapers, `TORUS` for rings/collars, and `UV_SPHERE`/`ICO_SPHERE` for domes/fasteners.
   - Set initial `size` (`0.001..1000.0`), `location`, `rotation_deg`, and `scale`.
4. Reuse identical parts via `scenesmith.duplicate_object` (`linked: true` for shared mesh instances like bolts/slats, `linked: false` when modifiers/UVs will differ) or `scenesmith.add_modifier` (`MIRROR` / `ARRAY`).
5. Refine placement with `scenesmith.transform_object` (`LOCAL` offsets for angled sub-parts, `WORLD` for global alignment).
6. Add non-destructive edge/thickness modifiers where appropriate (`BEVEL` with `limit_method: "ANGLE"`, `SOLIDIFY`, `WEIGHTED_NORMAL`).
7. Inspect assembled parts with `scenesmith.inspect_object` and run `scenesmith.audit_mesh` on primary meshes.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — confirm connection and scene units.
- `scenesmith.list_objects` — verify existing names and scene layout.
- `scenesmith.create_primitive` — create base parts with typed dimensions and segments.
- `scenesmith.duplicate_object` — instance or copy identical sub-parts with `offset`.
- `scenesmith.transform_object` — align sub-assemblies in `WORLD` or `LOCAL` space.
- `scenesmith.add_modifier` / `scenesmith.configure_modifier` — stack `BEVEL`, `SOLIDIFY`, `ARRAY`, or `MIRROR`.
- `scenesmith.inspect_object` / `scenesmith.audit_mesh` — verify dimensions and mesh integrity.

## Safety and rollback
- Avoid applying destructive modifiers (`apply_modifier`) until proportions are verified; if applied, obtain dry-run `confirm_token` first.
- Note limitation: joining multiple primitives into one single mesh (`Ctrl+J`) and `Apply Scale` (`Ctrl+A`) are `not_supported` via v1 typed tools; keep multi-part assemblies cleanly grouped in a named collection or guide the user to join/apply scale manually in Blender UI before final UV/export.

## Validation checklist
- Every part matches requested dimensions (`inspect_object.dimensions`) and aligns flush with adjacent parts.
- Linked vs unlinked duplication matches whether parts share mesh edits.
- Any object with non-unit `scale` is flagged for manual `Ctrl+A` before destructive bevels or export.

## Example request
"Assemble a steel display pedestal (0.6m x 0.6m base, 1.1m tall column, beveled top cap, and 4 corner bolts) in the `Prop_Pedestal` collection."

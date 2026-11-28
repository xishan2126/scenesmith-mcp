---
name: curve-sweep-generator
description: "Generate SceneSmith's CURVE_TUBE_GN node group template and audit curve/sweep tube setups for pipes, cables, and railings."
---

## When to use
Use this skill when creating cables, hoses, pipes, handrails, or neon tubing driven by curves using SceneSmith's Geometry Nodes tube template alongside manual curve path editing.

## Required inputs
- Existing curve object name (or target start/end path description) and desired tube radius (`0.005–0.25 m`).
- Cross-section resolution (`6–32` profile vertices), end-cap preference (open vs capped), and material preset (`PLASTIC`, `METAL`, `EMISSION`).

## Workflow
1. Run `scenesmith.ping` and `scenesmith.get_capabilities` to confirm `CURVE_TUBE_GN` node group support and object creation limits.
2. Inspect existing scene objects via `scenesmith.list_objects` and `scenesmith.inspect_object` to see whether a target `CURVE` object already exists and check its world scale/dimensions.
3. Generate the reusable `CURVE_TUBE_GN` Geometry Nodes group via `scenesmith.create_node_group` (`CURVE_TUBE_GN`), then inspect its inputs (radius, profile resolution, caps) and output connections with `scenesmith.inspect_node_tree`.
4. Create and assign the tube material via `scenesmith.create_material` (`METAL`, `PLASTIC`, or `EMISSION`), `scenesmith.configure_principled`, and `scenesmith.assign_material`.
5. **Manual Curve & Modifier Steps (`not_supported` in v0.1.0):** SceneSmith `create_primitive` supports mesh primitives (`CUBE`, `UV_SPHERE`, `ICO_SPHERE`, `CYLINDER`, `CONE`, `PLANE`, `TORUS`) and does not create Bezier/NURBS curves or attach `Geometry Nodes` modifiers directly. Instruct the user clearly to create/draw the `Curve` object in Blender UI (`Shift+A -> Curve -> Bezier`), add a `Geometry Nodes` modifier referencing `CURVE_TUBE_GN`, set the desired tube radius and resolution, and assign the prepared material inside the node group (`Set Material`) or object slot.
6. Verify the surrounding scene and save a checkpoint via `scenesmith.validate_scene` and `scenesmith.save_checkpoint`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Scene & curve check | `scenesmith.list_objects`, `scenesmith.inspect_object` | Check existing curves and scale |
| Tube GN template | `scenesmith.create_node_group`, `scenesmith.inspect_node_tree` | Generate & verify `CURVE_TUBE_GN` |
| Material prep | `scenesmith.create_material`, `scenesmith.configure_principled`, `scenesmith.assign_material` | Ready-to-bind cable/pipe/neon shader |
| Curve creation & attach | Manual in Blender UI (`not_supported`) | Create Bezier curve & attach `Geometry Nodes` |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before converting curves to baked meshes for export.
- Keep profile resolution reasonable (`8–16` sides for thin cables, `24–32` for hero pipes) to avoid bloating polycount on long runs.
- **Failure modes:** Sharp curve kinks (`<` tube radius) causing self-intersecting pinched geometry, unapplied non-uniform scale turning circular tubes oval, or forgetting UV unwrapping after converting a procedural tube to mesh for game export.

## Validation checklist
- [ ] `CURVE_TUBE_GN` group exists and passes `scenesmith.inspect_node_tree` with valid outputs.
- [ ] Tube material is created and configured via `scenesmith.configure_principled`.
- [ ] Manual curve creation and `Geometry Nodes` modifier binding steps are clearly specified if curve doesn't exist yet.
- [ ] Scale is `(1, 1, 1)` on the curve object so cross-sections stay circular.

## Example request
"Create a `CURVE_TUBE_GN` node group and a glossy black rubber `PLASTIC` material for the server-rack cables I'm about to draw."

---
name: procedural-mesh-from-spec
description: Generate procedural grids, scattered instanced details, and curve-swept tubes using SceneSmith's typed Geometry Nodes templates and modifier stacks.
---

## When to use
Use this skill when an asset specification calls for parametric grids, surface point scattering (pebbles, rivets, foliage proxy cubes), or tubing along a curve without writing raw Python or manual Geometry Nodes graphs.

## Required inputs
- Target object name (existing `MESH` or `CURVE` depending on template) or parameters for a new host mesh.
- Chosen Geometry Nodes template (`SIMPLE_SCATTER_GN`, `CURVE_TUBE_GN`, or `PROCEDURAL_GRID_GN`) and desired group name.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect `scenesmith.get_capabilities` to confirm Geometry Nodes operations are enabled.
2. Inspect or create the host object:
   - For `PROCEDURAL_GRID_GN` or `SIMPLE_SCATTER_GN`: inspect an existing `MESH` via `scenesmith.inspect_object` or create a host primitive with `scenesmith.create_primitive` (e.g., `PLANE` or `CUBE`).
   - For `CURVE_TUBE_GN`: verify an existing `CURVE` object exists via `scenesmith.list_objects` (`type_filter: "CURVE"`). Note: creating a new `CURVE` object from scratch is `not_supported` in v1 tools—instruct the user to add a Bezier/Path curve in Blender UI first.
3. Call `scenesmith.create_node_group` with `template` (`SIMPLE_SCATTER_GN`, `CURVE_TUBE_GN`, or `PROCEDURAL_GRID_GN`), `name`, and `attach_to_object` to automatically build and attach the Geometry Nodes modifier.
4. Inspect the attached graph via `scenesmith.inspect_node_tree` (`target_type: "GEOMETRY_MODIFIER"`, `target_name`, `modifier_name`) to confirm exposed sockets (`Density`/`Seed`, `Radius`, or `Size X`/`Size Y`/`Vertices X`/`Vertices Y`) and `output_connected: true`.
5. Note limitation: setting Geometry Nodes modifier input values (`Density`, `Radius`, `Size X`) or authoring custom procedural nodes beyond the 3 GN templates is `not_supported` via `configure_modifier` (which only accepts the 9 allowlisted standard modifiers)—guide the user to tweak the exposed modifier sliders in Blender's Modifier Properties panel, and optionally convert/apply via `scenesmith.apply_modifier` (dry-run -> confirm) when baking to static mesh.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and supported operations.
- `scenesmith.list_objects` / `scenesmith.inspect_object` — verify host `MESH` or `CURVE` object.
- `scenesmith.create_primitive` — create a host mesh for grid or scatter modifiers if needed.
- `scenesmith.create_node_group` — instantiate `SIMPLE_SCATTER_GN`, `CURVE_TUBE_GN`, or `PROCEDURAL_GRID_GN` and attach to object.
- `scenesmith.inspect_node_tree` — audit created Geometry Nodes graph and exposed group inputs.
- `scenesmith.apply_modifier` — optionally bake the Geometry Nodes result to mesh after dry-run confirmation.

## Safety and rollback
- `create_node_group` creates reusable `GeometryNodeTree` datablocks; save a checkpoint (`scenesmith.save_checkpoint`) before baking with `apply_modifier`.
- Failure mode: `SIMPLE_SCATTER_GN` instances fixed `0.15m` cubes by default in v1; inform the user if custom instance objects must be swapped manually in the Geometry Nodes editor.

## Validation checklist
- `inspect_node_tree` confirms `has_node_tree: true` and `output_connected: true`.
- Target object lists the attached `NODES` modifier in `inspect_object.modifiers`.
- User has clear instructions for adjusting exposed modifier inputs in Blender's Modifier Properties panel.

## Example request
"Attach a procedural grid Geometry Nodes setup to `Terrain_Base` and inspect its exposed inputs so I can tune resolution."

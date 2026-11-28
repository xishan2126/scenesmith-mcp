---
name: curve-based-modeling
description: Sweep existing Blender Curve objects into meshes using SceneSmith's CURVE_TUBE_GN Geometry Nodes template, and guide manual curve creation.
---

## When to use
Use this skill when turning existing splines/paths (cables, pipes, hoses, railings, neon tubes, trim profiles) into 3D tubular geometry using SceneSmith's Geometry Nodes tube template, or planning curve-to-mesh workflows.

## Required inputs
- Name of an existing `CURVE` object in the scene (or specification for one the user will draw in Blender).
- Desired tube radius in meters and whether the result should stay procedural or be baked to mesh.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect `scenesmith.get_capabilities`.
2. Search for existing curve objects with `scenesmith.list_objects` (`type_filter: "CURVE"`).
   - **Honest v1 boundary:** Creating a new `CURVE` object (`Bezier`, `NurbsPath`, `Circle`) or editing curve control points/handles is `not_supported` via `scenesmith.create_primitive` (which only builds `MESH` primitives). If no curve exists yet, instruct the user to add a curve in Blender (`Shift+A -> Curve -> Bezier` or `Path`), shape the control points in Edit Mode, and return to Object Mode.
3. Inspect the target `CURVE` object via `scenesmith.inspect_object` to confirm `type == "CURVE"`, `scale == [1, 1, 1]`, and world `location`/`dimensions`.
4. Attach SceneSmith's tubular Geometry Nodes template via `scenesmith.create_node_group`:
   - `template: "CURVE_TUBE_GN"`
   - `name: "SM_CurveTube_<Asset>"`
   - `attach_to_object: "<curve_object_name>"`
   This builds a `GeometryNodeCurveToMesh` swept with a 16-segment `GeometryNodeCurvePrimitiveCircle` and exposes a `Radius` float input.
5. Verify the attached graph with `scenesmith.inspect_node_tree` (`target_type: "GEOMETRY_MODIFIER"`, `target_name: "<curve_object_name>"`).
6. Inform the user to set the exact `Radius` value in Blender's Modifier Properties panel (`not_supported` via `configure_modifier`), and optionally bake (`apply_modifier`) or export (`export_asset`) once verified.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — confirm connectivity and node-group support.
- `scenesmith.list_objects` (`type_filter: "CURVE"`) — discover existing curve objects.
- `scenesmith.inspect_object` — check curve scale, location, and existing modifiers.
- `scenesmith.create_node_group` (`template: "CURVE_TUBE_GN"`) — build and attach the tube-sweep Geometry Nodes modifier.
- `scenesmith.inspect_node_tree` — verify the Geometry Nodes tree and `Radius` input socket.
- `scenesmith.assign_material` — assign a created material to the curve object if desired.

## Safety and rollback
- Save a checkpoint (`scenesmith.save_checkpoint`) before converting/applying the Geometry Nodes modifier to a static mesh.
- Failure mode: non-uniform `scale` on the `CURVE` object squashes the circular tube cross-section into an ellipse; flag any `scale != [1,1,1]` for manual `Ctrl+A -> Apply Scale`.

## Validation checklist
- Target object is confirmed `type: "CURVE"` with `[1.0, 1.0, 1.0]` scale.
- `CURVE_TUBE_GN` modifier is attached and `inspect_node_tree` reports `output_connected: true`.
- User has clear instruction to dial `Radius` in Modifier Properties.

## Example request
"Turn my existing `Cable_Spline_01` curve into a procedural 3D pipe using SceneSmith's curve tube node group and verify the modifier."

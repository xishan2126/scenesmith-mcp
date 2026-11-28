---
name: export-stl
description: Validate manifold watertight topology, outward normals, and millimeter/meter scale, then export verified STL meshes for 3D printing and fabrication. Use before slicing for FDM or SLA printers.
---

## When to use
Use this skill whenever preparing a 3D model for slicing (PrusaSlicer, Bambu Studio, Cura, Chitubox) or CNC/fabrication via `.stl`. Do not use for textured game/web assets (`export-gltf` or `export-fbx`).

## Required inputs
- Target `.stl` file path, target object name(s), and intended physical print dimensions (in mm or meters).
- Whether `scale_factor` conversion is needed (note: Blender `1.0` meter unit exports as `1.0` STL unit unless scaled `1000.0` for slicers expecting `1 unit = 1 mm`, OR modeled directly with `unit_settings` / explicit dimensions).

## Workflow
1. Verify connectivity and STL exporter availability (`exporters.stl: true`) via `scenesmith.ping` and `scenesmith.get_capabilities`.
2. Inspect scene units via `scenesmith.get_scene_summary` and exact object dimensions/scale via `scenesmith.inspect_object`. Verify printed dimensions match the user's real-world intent!
3. Run `scenesmith.audit_mesh` on every target mesh:
   - **Critical check:** `non_manifold_edges` MUST be `0`! Open holes, internal T-junctions, or non-manifold edges cause slicers to drop layers or fill holes unpredictably.
   - Check `degenerate_faces` and `loose_vertices`; clean tiny duplicate vertices with `scenesmith.merge_vertices` (dry-run + `confirm_token`) if needed.
4. Repair face winding via `scenesmith.recalculate_normals` (`inside: false`) so every triangle faces outward.
5. Run `scenesmith.validate_scene` (`profile: "PRINT_3D"`). Block export and report exact offending objects if any `fail` findings remain.
6. Export via `scenesmith.export_asset` (`format: "STL"`, `filepath`, `selected_only`, `object_names`, `apply_modifiers: true`, `scale_factor`), handling dry-run confirmation if overwriting. Verify `exported: true` and `size_bytes > 0`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and STL exporter.
- `scenesmith.get_scene_summary` / `scenesmith.inspect_object` — verify units and real-world dimensions.
- `scenesmith.audit_mesh` / `scenesmith.merge_vertices` / `scenesmith.recalculate_normals` — ensure watertight manifold geometry and outward normals.
- `scenesmith.validate_scene` (`PRINT_3D`) — final watertight preflight gate.
- `scenesmith.export_asset` (`format: "STL"`) — export `.stl` and verify file size.

## Safety and rollback
- Never export a non-manifold mesh as "print-ready"; report the exact `non_manifold_edges` count and guide `topology-repair` first.
- **Failure modes:** Exporting `0.05 m` (5 cm) at `scale_factor: 1.0` into a millimeter-assuming slicer shows a microscopic `0.05 mm` speck; unapplied `SOLIDIFY` or `BOOLEAN` modifiers not applied leave paper-thin shells.

## Validation checklist
- [ ] `scenesmith.audit_mesh` reports `0` non-manifold edges on exported meshes.
- [ ] `scenesmith.validate_scene` (`PRINT_3D`) passes with zero `fail` findings.
- [ ] Physical dimensions and `scale_factor` (meters vs mm slicer convention) are explicitly confirmed.
- [ ] `scenesmith.export_asset` confirms `.stl` exists with `size_bytes > 0`.

## Example request
"Check if `Bracket_Mount` is watertight and properly scaled (80 mm wide), then export `C:/Prints/bracket_mount.stl`."

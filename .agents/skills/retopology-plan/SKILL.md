---
name: retopology-plan
description: Measure high-poly mesh density and topology faults, apply safe Decimate/Triangulate passes when appropriate, and plan manual quad retopology.
---

## When to use
Use this skill when a sculpted, scanned, CAD-imported, or boolean-heavy mesh has excessive polygon density or chaotic triangles/ngons and needs either automated polygon reduction (`DECIMATE`) or a structured manual retopology plan for rigging/baking.

## Required inputs
- Target `MESH` object name and polygon budget (e.g., `< 15,000 tris` for game hero prop, `< 5,000 tris` for background prop).
- Purpose of the low-poly mesh (static prop LOD vs deforming character/creature).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the source mesh with `scenesmith.inspect_object` and `scenesmith.audit_mesh`.
2. Record exact baseline metrics: `vertices`, `faces`, `tris`, `quads`, `ngons`, `non_manifold_edges`, `disconnected_islands`, and `watertight`.
3. Duplicate a non-destructive backup copy via `scenesmith.duplicate_object` (`new_name: "<Obj>_Low"`, `linked: false`) and save a checkpoint (`scenesmith.save_checkpoint`) before altering topology.
4. Decide between automated reduction vs manual retopology honestly:
   - **Static / background / LOD mesh:** Add a `DECIMATE` modifier (`scenesmith.add_modifier`, `modifier_type: "DECIMATE"`, `params: {"ratio": 0.1–0.5}`, allowed `0.01..1.0`) on `<Obj>_Low`, optionally clean coplanar/loose verts (`merge_vertices`), and add `TRIANGULATE` (`keep_custom_normals: true`) before engine export.
   - **Deforming character, hard-surface hero bake, or CAD mess needing clean edge loops:** State clearly that manual quad retopology, Shrinkwrap-to-highpoly projection, and Remesh/QuadriFlow operators are `not_supported` via v1 typed tools. Provide a concrete retopology plan (target quad budget, key animation/silhouette loops, symmetry plane with `MIRROR` modifier, and high-to-low naming `<Asset>_High` / `<Asset>_Low`).
5. Once the user completes manual retopology in Blender UI and returns to Object Mode, run `scenesmith.audit_mesh` and `scenesmith.recalculate_normals` on the low-poly result.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.audit_mesh` — measure current polycount, quads/tris/ngons, and manifold faults.
- `scenesmith.duplicate_object` — create an independent `_Low` working copy (`linked: false`).
- `scenesmith.save_checkpoint` — create `.blend` backup before decimation or manual retopo.
- `scenesmith.add_modifier` / `scenesmith.configure_modifier` — add `DECIMATE` (`ratio` `0.01..1.0`), `MIRROR`, or `TRIANGULATE`.
- `scenesmith.recalculate_normals` — fix outward normals after retopo or decimation.

## Safety and rollback
- Never overwrite the original high-poly mesh; always work on a duplicated `_Low` object and keep `_High` intact for normal-map baking.
- Failure mode: `DECIMATE` on deforming meshes destroys joint edge loops; always route rigged/hero assets to manual quad retopology instead of `DECIMATE`.

## Validation checklist
- High-poly source remains untouched as `<Asset>_High`.
- Target polygon budget and quad/tri distribution are explicitly checked via `audit_mesh`.
- Resulting low-poly mesh has `non_manifold_edges: 0` and outward normals.

## Example request
"Inspect `Statue_Sculpt` and give me a retopology plan for a 10k-tri game asset, plus create a decimated LOD proxy copy."

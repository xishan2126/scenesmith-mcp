---
name: uv-seam-planning
description: Plan UV seam placement for hero and organic meshes, guide manual Blender seam marking, and execute ANGLE_BASED or CONFORMAL unwraps.
---

## When to use
Use this skill when `SMART_PROJECT` produces too many tiny fragmented islands on a hero prop, character, or curved surface, and clean artist-placed UV seams are needed before `ANGLE_BASED` or `CONFORMAL` unwrapping.

## Required inputs
- Target `MESH` object name and asset silhouette description (cylindrical parts, hard 90-degree edges, hidden back/bottom faces).
- Texture resolution target (determines padding/margin).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the mesh via `scenesmith.inspect_object` (`scale`, `mesh_stats`, `modifiers`) and `scenesmith.audit_mesh` (`tris`, `quads`, `ngons`, `disconnected_islands`).
2. Check existing UVs via `scenesmith.audit_uvs` to see current `island_count`, `texel_density_max_min_ratio`, and `zero_area_uv_faces`.
3. State the v1 tool boundary clearly: marking or clearing UV seams (`Ctrl+E -> Mark Seam`) in Edit Mode is `not_supported` via v1 typed tools. Never fabricate seam-marking execution.
4. Provide a concrete seam placement plan tailored to the mesh:
   - **Cylinders / pipes / limbs:** one longitudinal seam along the least-visible underside/back plus cap perimeter loops.
   - **Hard-surface boxes / housings:** seam along sharp `> 60°` creases or recessed panel grooves to isolate islands for bevel/normal baking.
   - **Symmetrical meshes:** verify whether `MIRROR` modifier is still unapplied (if unapplied, unwrap only the half-mesh and adjust UV mirror offset later in Blender UI).
5. Save a checkpoint (`scenesmith.save_checkpoint`), instruct the user to mark the seams in Edit Mode and return to Object Mode, then execute `scenesmith.unwrap_uvs` (`mode: "ANGLE_BASED"` for organic or `"CONFORMAL"` for planar/hard-surface, `island_margin: 0.02–0.04`).
6. Follow with `scenesmith.audit_uvs` to verify clean island separation and low distortion (`zero_area_uv_faces: 0`).

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.audit_mesh` — inspect scale, modifiers, and topology before planning seams.
- `scenesmith.audit_uvs` — baseline and post-unwrap UV island and density audit.
- `scenesmith.save_checkpoint` — save `.blend` before manual seam edits and re-unwrapping.
- `scenesmith.unwrap_uvs` — execute `ANGLE_BASED` or `CONFORMAL` unwrap once manual seams are marked.

## Safety and rollback
- Always ensure the user returns to Object Mode after marking seams before calling `unwrap_uvs`.
- Failure mode: forgetting a loop seam on closed tubular geometry causes `ANGLE_BASED` to stretch faces wildly; check `audit_uvs.texel_density_max_min_ratio` (values `>> 3.0` signal missed seams).

## Validation checklist
- Seam plan places cuts on sharp edges, grooves, or occluded undersides.
- Post-seam `unwrap_uvs` (`ANGLE_BASED` or `CONFORMAL`) completes in Object Mode.
- `audit_uvs` shows clean `island_count`, `zero_area_uv_faces: 0`, and balanced `texel_density_max_min_ratio`.

## Example request
"Plan where to place UV seams on `Helmet_Shell` so it bakes cleanly without fragmentation, then run an `ANGLE_BASED` unwrap once I mark them."

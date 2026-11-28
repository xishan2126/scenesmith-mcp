---
name: collision-and-domain-audit
description: Audit simulation domains, collider meshes, normals, scale, thickness, and intersection clearance to diagnose leaking, exploding, or unstable physics simulations. Use when rigid body, cloth, or fluid sims misbehave.
---

## When to use
Use this skill whenever a rigid-body, cloth, or Mantaflow fluid simulation tunnels, explodes at frame 1, leaks through walls, or falls through floors. Do not use for static game-engine collision proxy creation outside Blender physics.

## Required inputs
- Names of the domain/simulated object(s) and collider/effector object(s), plus simulation type (`rigid_body`, `cloth`, or `fluid`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and check scene units (`1.0 m` metric expected) via `scenesmith.get_scene_summary`.
2. Inspect every collider and simulated object via `scenesmith.inspect_object`:
   - Flag non-unit or negative object `scale` (`!= [1, 1, 1]`), which silently breaks physics margins and domain voxel alignment!
   - Flag extreme micro-dimensions (`< 0.02 m`), where default collision margins cause jitter/explosions.
3. Run `scenesmith.audit_mesh` on every collider and effector:
   - Check `non_manifold_edges`: open edges leak fluid or confuse `CONVEX_HULL`/`MESH` colliders.
   - Check `degenerate_faces` and duplicate vertices (`scenesmith.merge_vertices` dry-run + `confirm_token` if needed).
4. Check and repair face orientation via `scenesmith.recalculate_normals` so outward face normals push colliders out rather than pulling them inside.
5. Check whether thin single-sided bowls/walls need physical thickness (`scenesmith.add_modifier` `SOLIDIFY`, `thickness: 0.02–0.05 m`) and verify objects do not interpenetrate at `frame_start` (`inspect_object` locations/dimensions).
6. Report concrete fixes (`Apply Scale` in Blender UI, raise substeps/iterations, switch `MESH` rigid collider to `CONVEX_HULL` or compound primitives, increase `SOLIDIFY` thickness).

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — verify scene units and frame range.
- `scenesmith.inspect_object` — check scale, dimensions, and starting transforms for overlaps.
- `scenesmith.audit_mesh` — detect non-manifold edges, degenerate faces, and disconnected islands.
- `scenesmith.recalculate_normals` / `scenesmith.merge_vertices` — fix inverted normals and stray vertices.
- `scenesmith.add_modifier` (`SOLIDIFY`) — thicken paper-thin effector walls.

## Safety and rollback
- Run `merge_vertices` only after reviewing the dry-run vertex reduction count and obtaining `confirm_token`.
- **Failure modes:** Overlapping initial bounding boxes at frame 1 launch rigid bodies at supersonic speed; negative scale flips normals internally even after recalculation.

## Validation checklist
- [ ] All colliders and domains have positive unit scale (`[1, 1, 1]`) or are flagged for `Apply Scale`.
- [ ] Effectors are watertight/thickened and pass `scenesmith.audit_mesh` with outward normals.
- [ ] No initial interpenetration exists at `frame_start`.

## Example request
"My cloth cape keeps snagging and exploding on `Knight_Shoulder_Pad`, and liquid leaks out of `Cup_Collider`—audit both meshes."

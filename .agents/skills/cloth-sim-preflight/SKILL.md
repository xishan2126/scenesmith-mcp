---
name: cloth-sim-preflight
description: "Audit quad density, scale, normals, and collision clearance before guiding manual Blender Cloth simulation and cache baking."
---

## When to use
Use this skill before simulating flags, curtains, tablecloths, or garments so cloth topology deforms smoothly without tearing, snagging, or exploding on frame 1.

## Required inputs
- Cloth mesh object name and collider obstacle object name(s) (e.g., table, mannequin, flagpole).
- Fabric weight feel (light silk, medium cotton, heavy canvas/leather) and simulation frame range.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to confirm metric scale (`1.0 m`—cloth physics depends heavily on real-world size!).
2. Audit the cloth mesh via `scenesmith.inspect_object` and `scenesmith.audit_mesh`:
   - Check face breakdown (`tris` vs `quads`, `ngons`): cloth drapes cleanly on evenly sized **quads** (`1–5 cm` per edge for hero garments/tablecloths) and creases poorly on long skinny triangles or N-gons.
   - Check for loose vertices, non-manifold edges, or duplicate seam vertices (`scenesmith.merge_vertices` dry-run + `confirm_token`) that rip apart during simulation.
   - Verify uniform scale `(1, 1, 1)` on both cloth and collider objects.
3. Add a `SUBSURF` (`SIMPLE` mode for uniform quad subdivision before cloth) or post-cloth `SOLIDIFY` thickness placeholder via `scenesmith.add_modifier` + `scenesmith.configure_modifier` if the cloth is an infinitely thin single-sided sheet—remember `Cloth` simulates best on a **single-sided** mesh with `SOLIDIFY` stacked *after* `Cloth`!
4. Inspect collider clearance via `scenesmith.transform_object` (offset cloth `0.01–0.03 m` above collider surface on `frame_start`) and verify outward collider normals via `scenesmith.recalculate_normals`.
5. Set timeline bounds via `scenesmith.set_frame_range` and save a pre-sim checkpoint via `scenesmith.save_checkpoint`.
6. **Manual Cloth Modifier & Bake (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not add `Cloth` or `Collision` physics modifiers or bake cloth caches. Guide the user to add `Collision` (`Thickness Outer: 0.005–0.015 m`) on obstacles, add `Cloth` *before* `SOLIDIFY` on the fabric (`Quality Steps: 5–10`, `Self Collisions` enabled with `Distance: 0.005–0.015 m`), assign a `Pin` vertex group if hanging, and bake under `Cloth -> Cache`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Topology & scale audit | `scenesmith.inspect_object`, `scenesmith.audit_mesh` | Verify uniform quads, zero N-gons, `(1,1,1)` scale |
| Pre-sim mesh & modifiers | `scenesmith.merge_vertices`, `scenesmith.add_modifier`, `scenesmith.recalculate_normals` | `SUBSURF` (Simple) & `SOLIDIFY` prep |
| Clearance & timeline | `scenesmith.transform_object`, `scenesmith.set_frame_range`, `scenesmith.save_checkpoint` | Ensure `1–3 cm` start gap + checkpoint |
| Cloth & Collision bake | Manual in Blender UI (`not_supported`) | Add `Cloth`/`Collision` modifiers & bake |

## Safety and rollback
- Always save a `.blend` checkpoint via `scenesmith.save_checkpoint` before baking cloth caches or applying `Cloth` modifiers.
- **Failure modes:** Running `Cloth` on an already-thick `SOLIDIFY`-applied double-sided mesh (causes inner/outer walls to interpenetrate violently), starting cloth already intersecting the collider, or `Quality Steps` too low (`< 5`) on fast motion causing fabric pass-through.

## Validation checklist
- [ ] Cloth mesh is single-sided, predominantly quads, with clean `scenesmith.audit_mesh` results.
- [ ] Cloth clears collider surfaces by `>= 0.01 m` at `frame_start` and colliders have outward normals.
- [ ] Both cloth and colliders have `(1, 1, 1)` scale.
- [ ] Pre-bake checkpoint saved via `scenesmith.save_checkpoint`.

## Example request
"Preflight `Tablecloth_Plane` and `Dining_Table` for a 100-frame drape simulation—check quad density, clearance, and stack order."

---
name: rigid-body-setup
description: "Prepare collision proxies, clean scale/origins, and pre-sim checkpoints via SceneSmith while guiding manual Blender Rigid Body physics and baking."
---

## When to use
Use this skill when setting up falling props, domino chains, stacked crates, or smashing debris with Blender's Bullet Rigid Body engine so simulations stay stable without interpenetration explosions.

## Required inputs
- Participating active (dynamic) objects and passive (static floor/wall) objects.
- Expected collision shapes (`Box`, `Convex Hull`, `Sphere`, `Cylinder`, `Mesh`), initial clearance, and simulation frame range.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to confirm metric scale (`1.0 m`) and scene bounds.
2. Inspect every rigid-body participant via `scenesmith.inspect_object` and `scenesmith.audit_mesh`:
   - Verify uniform positive scale `(1, 1, 1)`—skewed or tiny (`< 0.05 m`) objects cause Bullet physics tunneling and jitter!
   - Confirm object origins sit cleanly at each object's geometric center of mass (not far off at world `(0,0,0)`), or rigid bodies will pivot weirdly around empty air.
   - Fix inverted normals (`scenesmith.recalculate_normals`) and merge loose seam verts (`scenesmith.merge_vertices` dry-run + `confirm_token`) so `Convex Hull` and `Mesh` colliders don't trap intersections.
3. Add simplified ground or wall primitives (`CUBE`, `PLANE`) via `scenesmith.create_primitive` if missing, and organize participants into `Physics_Active` and `Physics_Passive` collections via `scenesmith.organize_collections` (dry-run + `confirm_token`).
4. Set simulation timeline bounds via `scenesmith.set_frame_range` and save a pre-bake checkpoint via `scenesmith.save_checkpoint`.
5. **Manual Rigid Body Setup (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not add Rigid Body physics properties, configure mass/friction/bounciness/margin, or bake Rigid Body World caches. Guide the user clearly: in `Physics Properties -> Rigid Body`, assign `Active` or `Passive`, prefer `Box` / `Convex Hull` over `Mesh` for active objects, set `Collision Margin` (`0.002–0.01 m`), increase `Scene -> Rigid Body World -> Substeps Per Frame (10–20)` for stacked props, and bake under `Rigid Body World -> Cache -> Bake`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Scale, COM & mesh audit | `scenesmith.inspect_object`, `scenesmith.audit_mesh`, `scenesmith.recalculate_normals` | Check uniform scale & outward normals |
| Static floor/proxies | `scenesmith.create_primitive`, `scenesmith.transform_object` | Build non-overlapping passive floor/walls |
| Organize & timeline | `scenesmith.organize_collections`, `scenesmith.set_frame_range`, `scenesmith.save_checkpoint` | Isolate physics groups & pre-bake checkpoint |
| Rigid Body & bake | Manual in Blender UI (`not_supported`) | Assign Active/Passive, substeps, & bake cache |

## Safety and rollback
- Always save a `.blend` checkpoint via `scenesmith.save_checkpoint` before running physics bakes or applying `Visual Transform` to freeze settled poses.
- Ensure initial frame (`frame_start`) geometry has zero overlapping bounding boxes before enabling physics.
- **Failure modes:** Stacked crates overlapping by `1 mm` exploding at frame 2, off-center origins causing unnatural spinning, or `Mesh` collision shape on two active dynamic objects causing tunneling/instability.

## Validation checklist
- [ ] All active/passive objects have `(1, 1, 1)` scale and clean outward normals (`scenesmith.audit_mesh`).
- [ ] Initial frame transforms show zero interpenetration between stacked objects.
- [ ] `set_frame_range` matches intended simulation length and pre-bake checkpoint is saved.
- [ ] Manual instructions specify `Convex Hull`/`Box` shapes and substeps (`10–20`).

## Example request
"Prepare `Crate_Stack` and `Warehouse_Floor` for a falling rigid body collapse over frames 1–150—audit scale/overlap and give me exact Blender Rigid Body settings."

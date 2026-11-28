---
name: fluid-sim-preflight
description: "Build watertight domain and obstacle proxies, audit manifoldness and cache paths, and guide manual Mantaflow fluid/smoke setup in Blender."
---

## When to use
Use this skill before simulating liquids, smoke, or fire in Blender's Mantaflow solver so domains enclose flows tightly, effectors don't leak, and disk cache paths are clean.

## Required inputs
- Simulation type (liquid pour/splash vs gas/smoke/fire) and bounding volume (`width x depth x height` in meters).
- Emitter/inflow object name(s), collider/effector object name(s), and simulation frame range.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to confirm metric units (`1.0 m`) and scene structure.
2. Create or inspect the **Domain** bounding volume via `scenesmith.create_primitive` (`CUBE`) and `scenesmith.transform_object`: keep the domain as tight around the active flow region as possible—wasted empty domain volume wastes voxel resolution! Ensure domain scale is clean (`(1, 1, 1)` preferred after sizing, or warn user to `Apply Scale` in Blender UI if scaled unevenly).
3. Audit every **Flow** and **Effector** mesh via `scenesmith.inspect_object` and `scenesmith.audit_mesh`:
   - Liquid effectors (cups, pipes, bowls) MUST be watertight/manifold with outward normals (`scenesmith.recalculate_normals`) and sufficient wall thickness (`scenesmith.add_modifier` `SOLIDIFY` `0.02–0.05 m` if single-sided), otherwise particles tunnel straight through thin walls!
   - Merge stray seam gaps via `scenesmith.merge_vertices` (dry-run + `confirm_token`).
4. Organize `Fluid_Domain`, `Fluid_Flow`, and `Fluid_Effectors` into a dedicated `Fluid_Sim` collection via `scenesmith.organize_collections` (dry-run + `confirm_token`), check existing cache dependencies via `scenesmith.get_project_dependencies`, set frame bounds via `scenesmith.set_frame_range`, and save a checkpoint via `scenesmith.save_checkpoint`.
5. **Manual Mantaflow Setup & Baking (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not configure `Fluid` physics modifiers (`Domain`/`Flow`/`Effector`) or trigger Mantaflow data/mesh bakes. Instruct the user clearly: add `Physics -> Fluid -> Domain` (`Gas` or `Liquid`), set `Resolution Divisions` (`64` test, `128–256` final), enable `Is Planar` only for thin effectors or raise `Surface Thickness` (`0.5–1.0`), choose `Modular` or `All` cache type with an explicit local folder, and run `Bake Data` (and `Bake Mesh` for liquid).

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Tight domain proxy | `scenesmith.create_primitive`, `scenesmith.transform_object` | Enclose active sim volume tightly |
| Watertight effector audit | `scenesmith.audit_mesh`, `scenesmith.recalculate_normals`, `scenesmith.add_modifier` | Check manifoldness & add `SOLIDIFY` thickness |
| Organization & dependencies | `scenesmith.organize_collections`, `scenesmith.get_project_dependencies`, `scenesmith.set_frame_range` | Group sim objects & check cache paths |
| Mantaflow & bake | Manual in Blender UI (`not_supported`) | Add `Fluid` modifiers & run `Bake Data/Mesh` |

## Safety and rollback
- Always save a `.blend` checkpoint via `scenesmith.save_checkpoint` before running Mantaflow bakes; high-resolution (`>= 256`) liquid bakes can write tens of gigabytes of OpenVDB cache files.
- Verify the `.blend` file has been saved (`save_checkpoint`) so relative `//cache_fluid` paths resolve predictably.
- **Failure modes:** Paper-thin single-sided bowl leaking liquid everywhere, huge domain box starving voxel resolution, or unbaked `Replay` cache appearing empty on command-line/headless render.

## Validation checklist
- [ ] Domain bounds tightly enclose inflow and splash area without clipping effectors.
- [ ] Effector meshes pass `scenesmith.audit_mesh` with outward normals and physical wall thickness.
- [ ] Timeline range is set via `scenesmith.set_frame_range` and checkpoint saved via `scenesmith.save_checkpoint`.
- [ ] Manual Mantaflow settings specify test resolution (`64`) before final bake (`128+`).

## Example request
"Preflight `Glass_Pitcher` and `Pour_Spout` for a 120-frame liquid pour simulation—build a tight domain box, audit watertightness, and give me Mantaflow settings."

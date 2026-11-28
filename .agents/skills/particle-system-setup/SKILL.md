---
name: particle-system-setup
description: Prepare emitter meshes, collection/instance source props, scale audits, and frame bounds, while guiding manual Blender Particle System or Geometry Nodes instancing setup. Use for sparks, debris, rain, or scattered particles.
---

## When to use
Use this skill when setting up hair/emitter particle systems (sparks, dust, debris, rain) or deciding between legacy Particle Systems vs Geometry Nodes scatter. Use `geometry-node-scatter` directly if static surface scattering is all you need.

## Required inputs
- Emitter object name, particle source object(s) (if instanced), approximate particle count, lifetime, and animation frame range.
- Whether particles are static scatter (prefer Geometry Nodes) or dynamic physics particles (Particles / Simulation Nodes).

## Workflow
1. Verify connectivity with `scenesmith.ping` and `scenesmith.get_capabilities`.
2. Inspect the emitter and source instance objects via `scenesmith.inspect_object` and `scenesmith.audit_mesh`:
   - Confirm unit scale (`[1, 1, 1]`) and outward normals (`scenesmith.recalculate_normals`) on the emitter so particle velocities emit in the expected direction.
   - Check vertex/poly budget of particle instance objects so instancing `1,000–10,000` particles won't exhaust memory.
3. Organize emitter and particle source objects cleanly into dedicated collections (`Particles_Emitter`, `Particles_Sources`) via `scenesmith.organize_collections` (dry-run + `confirm_token`).
4. Set timeline frame range and FPS via `scenesmith.set_frame_range`, and save a `.blend` checkpoint via `scenesmith.save_checkpoint`.
5. **Manual Particle System setup (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not create or bake Blender `ParticleSettings` modifiers. Guide the user in `Properties -> Particles -> '+'`: select `Emitter`, set `Number` (start conservative, e.g. `200–1000`), `Frame Start`/`End`, `Lifetime`, `Render -> Render As -> Object/Collection`, and set `Cache -> Disk Cache` before baking. Recommend `SIMPLE_SCATTER_GN` (`scenesmith.create_node_group`) instead if no time-based motion is needed.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.audit_mesh` / `scenesmith.recalculate_normals` — validate emitter scale, normals, and instance polycount.
- `scenesmith.organize_collections` — group emitter and source instances (requires `confirm_token`).
- `scenesmith.set_frame_range` / `scenesmith.save_checkpoint` — lock frame range and save safety checkpoint.
- `scenesmith.create_node_group` (`SIMPLE_SCATTER_GN`) — optional static scatter alternative.

## Safety and rollback
- Save a checkpoint before adding high-count (`> 10,000`) particle emitters or Viewport `Display Amount` 100%, which can freeze the viewport.
- **Failure modes:** Non-uniform scale on source instances distorts emitted debris; inverted emitter normals fire particles inward; missing `Bake` causes jumping particles on render farms.

## Validation checklist
- [ ] Emitter and source objects have clean unit scale (`[1, 1, 1]`) and outward normals.
- [ ] Source instance polycount is lightweight enough for the requested particle count.
- [ ] Timeline range is set and a `.blend` checkpoint is saved before manual particle baking.

## Example request
"Prepare `Welding_Nozzle` and `Spark_Chip` for a 150-frame sparks particle emitter and walk me through the particle settings."

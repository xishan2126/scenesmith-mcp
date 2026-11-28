---
name: simulation-cache-management
description: Audit external simulation cache paths, frame ranges, and `.blend` save status before baking, archiving, or handing off physics scenes. Use before heavy bakes or project delivery.
---

## When to use
Use this skill before running long cloth, rigid-body, particle, or Mantaflow fluid bakes, or when diagnosing why a simulation plays differently on render vs viewport or fails after moving folders.

## Required inputs
- Expected simulation frame range (`start`..`end`, `fps`) and target local `.blend` / cache directory path.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect scene state via `scenesmith.get_scene_summary`.
2. Confirm the `.blend` file has a saved local path (`filepath != null`). If unsaved, explain that relative `//cache_*` paths cannot resolve reliably and save a versioned checkpoint via `scenesmith.save_checkpoint`.
3. Inspect existing external references via `scenesmith.get_project_dependencies` and run `scenesmith.validate_scene` (`profile: "HANDOFF"`).
4. Align and verify playback bounds via `scenesmith.set_frame_range` (`frame_start`, `frame_end`, `fps`) so simulation cache end frames match the intended render range.
5. **Manual cache baking & disk-budget guidance (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not invoke physics cache bakes or inspect raw OpenVDB cache frame sequences on disk. Instruct the user clearly:
   - Use **Modular / External disk caches** (never leave `Replay` mode on heavy fluid/cloth sims intended for CLI rendering).
   - Estimate disk size conservatively before baking high-res fluid grids (`>= 128` divisions) or sub-stepped cloth.
   - Verify every baked frame exists (`frame_start..frame_end`) in the Physics Cache panel before closing or submitting to render.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — check saved `.blend` path and frame range.
- `scenesmith.get_project_dependencies` / `scenesmith.validate_scene` — audit external paths and handoff readiness.
- `scenesmith.set_frame_range` — synchronize scene frame bounds with cache bounds.
- `scenesmith.save_checkpoint` — save versioned `.blend` so relative cache paths resolve cleanly.

## Safety and rollback
- Never overwrite an existing `.blend` checkpoint without explicit `confirm_token`; use `save_checkpoint` versioned naming (`_v001`, `_v002`).
- **Failure modes:** Moving a `.blend` without its adjacent cache folder breaks baked playback; mismatched `frame_end` between scene and cache truncates motion mid-shot.

## Validation checklist
- [ ] `.blend` file is saved to a valid local path (`save_checkpoint` or existing `filepath`).
- [ ] Scene `frame_start`, `frame_end`, and `fps` match intended simulation bake bounds.
- [ ] Manual disk-cache verification steps are clearly communicated (never fabricate bake completion).

## Example request
"Prepare my cloth and fluid scene for baking frames 1–240 and verify the `.blend` path and cache checklist before I archive it."

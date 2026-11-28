---
name: render-readiness-audit
description: Audit active camera, render engine, resolution, frame range, output path, lights, and missing external dependencies before committing to expensive or final renders. Use before rendering.
---

## When to use
Use this skill as a mandatory gate before launching high-sample, 4K, or multi-frame final renders. Do not use for game-engine mesh/UV export checks (`export-gltf` or `export-fbx`).

## Required inputs
- Target render type (single still vs animation sequence) and intended output file path.

## Workflow
1. Verify bridge connectivity via `scenesmith.ping` and inspect capabilities via `scenesmith.get_capabilities`.
2. Gather full render and scene state using `scenesmith.get_scene_summary` and `scenesmith.get_render_status`.
3. Run `scenesmith.validate_scene` (`profile: "RENDER_READY"`), and also inspect external textures/libraries via `scenesmith.get_project_dependencies` to catch missing images (`exists: false`) that would render magenta!
4. Check for hidden viewport-vs-render mismatches by inspecting key hero objects/lights via `scenesmith.list_objects` and `scenesmith.inspect_object` (`hide_viewport` vs `hide_render` discrepancies, plus modifier `show_viewport` vs `show_render`).
5. Present a structured pass/warn/fail readiness report covering:
   - Active camera and clip planes (`inspect_object` on active camera)
   - Render engine, resolution, `%` scale (`100%` for final!), samples, denoiser, `view_transform`
   - Lighting presence and missing external dependencies
   - Output format and validated local output path
6. Only if all blockers are resolved and the user explicitly confirms rendering, run `scenesmith.render_scene` (dry-run preview first -> `confirm_token`), then verify the created file via `scenesmith.get_render_status`.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_capabilities` — verify bridge and engine support.
- `scenesmith.get_scene_summary` / `scenesmith.get_render_status` — inspect engine, camera, resolution, frame range, and output path.
- `scenesmith.validate_scene` (`RENDER_READY`) — run built-in preflight checks.
- `scenesmith.get_project_dependencies` — verify all external images/fonts/libraries exist.
- `scenesmith.list_objects` / `scenesmith.inspect_object` — catch `hide_render` or camera clip issues.
- `scenesmith.render_scene` — dry-run cost check + confirmed still render.

## Safety and rollback
- Never launch `render_scene` without inspecting the dry-run cost summary and receiving confirmation (`confirm_token`).
- **Failure modes:** Leaving `resolution_percentage: 50%` on a final render, forgetting an object hidden in viewport (`hide_viewport: true`) is still visible in render (`hide_render: false`), or rendering with a missing HDRI/albedo map.

## Validation checklist
- [ ] `scenesmith.validate_scene` (`RENDER_READY`) reports zero `fail` findings.
- [ ] `scenesmith.get_project_dependencies` confirms zero missing unpacked images.
- [ ] `hide_render` and modifier `show_render` states match intended visibility on hero assets.
- [ ] Output path is valid and post-render file verification succeeds if rendered.

## Example request
"Run a full render-readiness audit on my scene before I render the final 4K Cycles still."

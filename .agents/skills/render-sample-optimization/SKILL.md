---
name: render-sample-optimization
description: Balance Cycles or EEVEE sample counts, resolution scale, and preview vs final presets to cut render time without sacrificing surface readability. Use when optimizing render cost.
---

## When to use
Use this skill when renders take too long, when stepping up from draft test renders to production quality, or when estimating render cost before committing to `render_scene`. Do not use for denoiser selection alone (`denoising-quality-check`).

## Required inputs
- Current render engine (`CYCLES` or `BLENDER_EEVEE`), quality tier (`draft`, `lookdev`, `final`), and target turnaround/hardware constraints.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect current engine, resolution, and samples via `scenesmith.get_scene_summary` and `scenesmith.get_render_status`.
2. Choose an appropriate preset and apply via `scenesmith.configure_render`:
   - **Draft test (`BLENDER_EEVEE`):** `samples: 16–32`, `resolution_percentage: 50`, `use_denoising: false` (or `true` if raytracing enabled).
   - **Draft test (`CYCLES`):** `samples: 32–64`, `resolution_percentage: 50`, `use_denoising: true`.
   - **Lookdev (`CYCLES`):** `samples: 128`, `resolution_percentage: 75–100`, `use_denoising: true`.
   - **Final production (`CYCLES`):** `samples: 256–512` (or `1024` for heavy glass/interior bounce scenes), `resolution_percentage: 100`, `use_denoising: true`.
3. For manual Cycles bounce/noise tuning (`not_supported` in `configure_render` v0.1.0), guide the user in `Properties -> Render -> Light Paths` and `Sampling`: enable `Adaptive Sampling` (`Noise Threshold: 0.01–0.02` final, `0.05` draft), set `Max Bounces` (`Total: 8`, `Diffuse: 3–4`, `Glossy: 4`, `Transmission: 8–12`), and use `Sample Clamping -> Indirect: 5.0–10.0` to tame fireflies.
4. Run a dry-run on `scenesmith.render_scene` to inspect the cost estimate before committing with `confirm_token`.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.get_scene_summary` / `scenesmith.get_render_status` — inspect current samples and resolution.
- `scenesmith.configure_render` — apply `samples`, `resolution_percentage`, and `use_denoising`.
- `scenesmith.render_scene` — preview render cost (dry-run) and render only with confirmation.

## Safety and rollback
- Never raise `samples` above `512` or `resolution` to 4K (`3840x2160`) for a quick test without confirming with the user first.
- **Failure modes:** Setting `samples: 8` with denoising smears textures into watercolor blobs; setting `Clamping Direct` too low kills specular highlights and HDR range.

## Validation checklist
- [ ] `samples` and `resolution_percentage` match draft vs lookdev vs final intent.
- [ ] `use_denoising` is enabled appropriately for `CYCLES` low/medium sample budgets.
- [ ] Manual `Noise Threshold` and `Light Paths` guidance is provided if `CYCLES` is active.

## Example request
"My Cycles render at 2000 samples is taking forever for a lookdev check—optimize it for a fast clean preview at 1080p."

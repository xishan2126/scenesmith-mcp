---
name: denoising-quality-check
description: Configure render denoising and diagnose fireflies, plastic texture smearing, or temporal flicker in noisy renders. Use when balancing denoising against fine surface detail.
---

## When to use
Use this skill when a render shows grainy shadow noise, bright white firefly pixels, or mushy over-denoised textures/hair. Do not use for shader/texture bugs (`shader-node-debug`).

## Required inputs
- Active render engine (`CYCLES` vs `BLENDER_EEVEE`), observed artifact (grain/fireflies vs waxy smudged detail vs animation flicker), and target sample budget.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect active render and sample configuration via `scenesmith.get_scene_summary` and `scenesmith.get_render_status`.
2. Toggle or verify denoising via `scenesmith.configure_render` (`use_denoising: true/false`, paired with appropriate `samples`):
   - If textures/micro-bumps look waxy or smeared, `samples` are too low for the denoiser to reconstruct detail—raise `samples` (`32 -> 128–256`) rather than relying purely on aggressive denoising.
   - If bright single-pixel fireflies remain after denoising, inspect light powers (`scenesmith.list_objects` `type_filter: "LIGHT"`, `scenesmith.inspect_object`) for tiny high-wattage point/area emitters (`< 0.05 m` radius) or emissive meshes with extreme `emission_strength`.
3. **Manual Denoiser Pass & Albedo/Normal guidance (`not_supported` in v0.1.0):** SceneSmith v0.1.0 exposes `use_denoising` boolean without switching denoiser algorithm (`OPENIMAGEDENOISE` vs `OPTIX`) or pass mode (`Albedo and Normal`). Instruct the user in `Properties -> Render -> Sampling -> Denoise`: choose `OpenImageDenoise` (`Albedo and Normal` passes) with `Accurate` prefilter for final stills, and use `OptiX` or higher samples (`>= 128`) + compositor temporal stability checks for animations.
4. Confirm updated settings via `scenesmith.get_render_status`.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.get_scene_summary` / `scenesmith.get_render_status` — inspect engine, samples, and `use_denoising`.
- `scenesmith.list_objects` / `scenesmith.inspect_object` — check tiny bright lights causing fireflies.
- `scenesmith.configure_render` — set `use_denoising` and sample budget.

## Safety and rollback
- Do not promise that turning `use_denoising: true` fixes zero-sample or poorly lit scenes; verify a test frame via `render_scene` (dry-run + `confirm_token`) and `get_render_status`.
- **Failure modes:** `OptiX` or low-sample `OIDN` without `Albedo + Normal` blurs fine fabric/bump texture; `use_denoising` on <16 samples creates blotchy temporal shimmer across animation frames.

## Validation checklist
- [ ] `use_denoising` and `samples` are balanced (`>= 64` lookdev, `>= 128–256` final for `CYCLES`).
- [ ] Tiny high-energy firefly light sources are checked.
- [ ] Manual `OpenImageDenoise` (`Albedo and Normal`, `Accurate`) settings are documented where applicable.

## Example request
"My Cycles leather chair render looks waxy and smeared even with denoising enabled—check my sample and denoiser settings."

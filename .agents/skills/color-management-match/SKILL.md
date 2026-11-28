---
name: color-management-match
description: Configure Blender color management (view transform, look, exposure) for AgX, Filmic, or Standard pipelines while avoiding clipped highlights or washed-out colors. Use when render tones look off.
---

## When to use
Use this skill when renders appear overly dark, washed out, neon-clipped, or inconsistent between photoreal PBR and graphic/toon outputs. Do not use for individual shader `sRGB`/`Non-Color` texture checks (`shader-node-debug`).

## Required inputs
- Target aesthetic (`Photoreal / Cinematic` -> `AgX`, `Legacy` -> `Filmic`, `Graphic / Toon / 2D` -> `Standard`).
- Desired contrast `look` (e.g., `None`, `AgX - Medium High Contrast`, `AgX - High Contrast`) and exposure adjustment (`EV` stops).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect current color management (`view_transform`, `look`) via `scenesmith.get_scene_summary`.
2. Verify scene light intensities (`scenesmith.list_objects` `LIGHT`, `scenesmith.inspect_object`) before blaming color management—under-lit scenes shouldn't be fixed solely by cranking `exposure`.
3. Configure color management via `scenesmith.configure_render`:
   - `view_transform`: `"AgX"` (modern photoreal default with smooth highlight roll-off), `"Filmic"`, or `"Standard"` (uncompressed 1:1 display for toon/UI/emission-accurate graphics).
   - `look`: e.g. `"None"` for neutral lookdev or `"AgX - Medium High Contrast"` / `"AgX - Punchy"` (verify exact look string in Blender UI if custom OCIO config is loaded).
   - `exposure`: `-5.0..5.0` EV stops (keep within `-1.5..+1.5` normally).
4. Note `gamma` and `Sequencer` / `Display Device` (`sRGB`, `Display P3`, `Rec.2020`) are manual in `Properties -> Render -> Color Management` (`not_supported` in `configure_render` v0.1.0).
5. Re-check updated settings with `scenesmith.get_scene_summary` or `scenesmith.get_render_status`.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.get_scene_summary` — read current `view_transform`, `look`, and scene lighting context.
- `scenesmith.list_objects` / `scenesmith.inspect_object` — verify light powers before adjusting exposure.
- `scenesmith.configure_render` — set `view_transform`, `look`, and `exposure`.
- `scenesmith.get_render_status` — verify persisted render/color state.

## Safety and rollback
- Warn before switching `view_transform` to `Standard` in PBR scenes, as bright highlights > `1.0` will hard-clip and shift hue.
- **Failure modes:** Using `AgX` on a flat 2D sprite/toon render mutes saturated brand hex colors; cranking `exposure +3 EV` instead of fixing weak lights blows out highlights.

## Validation checklist
- [ ] `view_transform` matches project intent (`AgX` photoreal vs `Standard` graphic/toon).
- [ ] `exposure` stays in a sane trim range (`-2.0..+2.0` EV) and light powers are balanced.
- [ ] Output image format (`PNG` 8/16-bit display-referred vs `OPEN_EXR` scene-linear) is consistent with downstream compositing.

## Example request
"My photoreal product render looks flat and gray—switch color management to `AgX` with `AgX - Medium High Contrast` and +0.3 EV exposure."

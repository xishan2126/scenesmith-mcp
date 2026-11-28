---
name: multi-camera-layout
description: "Set up and organize a multi-angle camera suite (hero, detail, wide, back) for product packs, architectural walkthroughs, or QA sheets."
---

## When to use
Use this skill when a scene requires standardized coverage across multiple viewpoints (e.g., Hero 3/4, Front, Detail Macro, Top/Establishing) with clean collection management and consistent lens/clip defaults.

## Required inputs
- Target subject(s) or room/zone names to cover.
- List of requested angles and focal lengths (e.g., `35 mm` wide, `50 mm` standard, `85–100 mm` detail).
- Preferred naming convention (`Cam_01_Hero`, `Cam_02_Detail`) and which camera should remain active.

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to inspect existing cameras and current output resolution.
2. List existing cameras via `scenesmith.list_objects` (`type_filter="CAMERA"`) and inspect target bounding boxes with `scenesmith.inspect_object`.
3. Create each camera cleanly using `scenesmith.create_camera` with explicit focal length (`24–135 mm`), clip planes (`clip_start: 0.02–0.1 m`, `clip_end: 200–1000 m`), and `Track To` target centered on the subject or detail zone.
4. Refine angle offsets with `scenesmith.transform_object` so cameras do not sit inside walls, props, or light emitters.
5. Group all cameras into a `Cameras` collection using `scenesmith.organize_collections` (dry-run preview + `confirm_token`) and ensure consistent naming via `scenesmith.rename_objects` if legacy names conflict.
6. Note: SceneSmith `render_scene` executes one still render at a time for the active camera (`not_supported` for batch multi-camera queue in one call). To verify multiple views, sequentially activate each camera with `scenesmith.set_active_camera` and run user-approved preview renders via `scenesmith.render_scene` with unique output filenames in `scenesmith.configure_render`, leaving the primary hero camera active at the end.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Camera & bounds audit | `scenesmith.list_objects`, `scenesmith.inspect_object` | Check existing cams and subject extents |
| Create & place cameras | `scenesmith.create_camera`, `scenesmith.transform_object` | Distinct focal lengths and `Track To` targets |
| Collection & naming | `scenesmith.organize_collections`, `scenesmith.rename_objects` | Both require dry-run + `confirm_token` |
| Active switch & verify | `scenesmith.set_active_camera`, `scenesmith.configure_render`, `scenesmith.render_scene` | Preview angles sequentially; restore primary camera |

## Safety and rollback
- Save a `.blend` checkpoint with `scenesmith.save_checkpoint` before deleting or renaming existing cameras.
- Never overwrite render output paths across angles—update `configure_render` output path per angle before calling `render_scene`.
- **Failure modes:** Camera placed behind an area light plane blocking the lens, `Track To` aimed at an object origin outside the detail area, or forgetting to restore the primary hero camera after testing secondary angles.

## Validation checklist
- [ ] All cameras live in a dedicated `Cameras` collection with unique descriptive names.
- [ ] Each camera clears surrounding geometry (`clip_start` unobstructed).
- [ ] Primary hero camera is restored via `scenesmith.set_active_camera`.
- [ ] Any preview renders verified via `scenesmith.get_render_status` saved to distinct files.

## Example request
"Create a four-camera product suite around `Coffee_Grinder` (Hero 3/4 65 mm, Top-Down 50 mm, Dial Detail 100 mm, Wide Studio 35 mm) in a `Cameras` collection."

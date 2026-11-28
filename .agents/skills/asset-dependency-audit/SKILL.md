---
name: asset-dependency-audit
description: Audit external image textures, linked .blend libraries, and custom fonts to catch missing paths, wrong color spaces, or unpacked assets before handoff.
---

## When to use
Use this skill before sharing a `.blend` file, packing/archiving a project, rendering on another machine, or diagnosing pink missing-texture shaders.

## Required inputs
- Open `.blend` scene (saved or unsaved) with textures, linked libraries, or fonts to verify.

## Workflow
1. Verify connectivity with `scenesmith.ping` and check `scenesmith.get_scene_summary` for missing-image warnings and `filepath`.
2. Call `scenesmith.get_project_dependencies` (or read `scenesmith://project/dependencies`) to retrieve:
   - `blend_filepath`
   - `images`: `name`, `filepath`, `packed`, `exists`, `colorspace`
   - `libraries`: `name`, `filepath`, `exists`
   - `fonts`: `name`, `filepath`, `packed`
3. Inspect material node trees via `scenesmith.inspect_node_tree` (`target_type: "MATERIAL"`) for any image flagged `exists: false` or suspicious `colorspace` (e.g., normal/roughness maps mistakenly set to `sRGB` instead of `Non-Color`).
4. For broken or misconfigured local image textures on Principled materials, relink valid local files using `scenesmith.connect_texture` with the correct `role` (`BASE_COLOR`, `ROUGHNESS`, `METALLIC`, `NORMAL`, `EMISSION`, `ALPHA`) and explicit `colorspace` (`sRGB` or `Non-Color`).
5. For missing linked `.blend` libraries, missing fonts, or packing all external data into the `.blend` (`File -> External Data -> Pack Resources`), state clearly that those operations are `not_supported` via v1 typed tools and guide the user in Blender UI.
6. Run `scenesmith.validate_scene` (`profile: "HANDOFF"` or `"RENDER_READY"`) to confirm dependencies pass preflight.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.get_scene_summary` — check `.blend` save state and external image warnings.
- `scenesmith.get_project_dependencies` / `scenesmith://project/dependencies` — audit all external image, library, and font paths without reading binary bytes.
- `scenesmith.inspect_node_tree` — trace which materials reference broken or mis-spaced textures.
- `scenesmith.connect_texture` — relink validated local image paths with proper shader role and `colorspace`.
- `scenesmith.validate_scene` — run `HANDOFF` or `RENDER_READY` validation checks.

## Safety and rollback
- `connect_texture` validates local file paths (rejects traversal/UNC/device paths) and requires `must_exist=True` for `.png`, `.jpg`, `.jpeg`, `.tga`, `.exr`, `.tif`, `.tiff`, `.webp`, `.bmp`.
- Save a versioned checkpoint (`scenesmith.save_checkpoint`) before relinking multiple textures or before the user packs resources in Blender UI.
- Failure mode: `get_project_dependencies` reports existence at current OS path; relative `//` paths fail if the `.blend` has never been saved (`blend_filepath: null`).

## Validation checklist
- Every entry in `images` and `libraries` has `exists: true` (or `packed: true`).
- Data maps (`ROUGHNESS`, `METALLIC`, `NORMAL`, `ALPHA`) use `Non-Color`; color maps (`BASE_COLOR`, `EMISSION`) use `sRGB`.
- `validate_scene` (`HANDOFF`) passes with zero missing-dependency errors.

## Example request
"Audit all external textures, linked libraries, and fonts in this scene and tell me which files are missing or using the wrong color space."

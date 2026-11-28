---
name: uv-checker-audit
description: Prepare a temporary UV checker preview material from a local checker image, audit UV metrics, and guide viewport distortion inspection.
---

## When to use
Use this skill when visually inspecting a mesh for UV stretching, aspect distortion, flipped UV islands, or orientation before committing to final PBR texturing.

## Required inputs
- Target `MESH` object name(s).
- Path to a validated local UV checker image file on disk (`.png`, `.jpg`, `.exr`, etc.) if visual shader preview is desired.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the target object via `scenesmith.inspect_object` (`materials`, `mesh_stats.uv_layers`, `scale`). Record existing material slot assignments so they can be restored cleanly after the check!
2. Run `scenesmith.audit_uvs` first to catch quantitative distortion indicators (`texel_density_max_min_ratio`, `zero_area_uv_faces`, `out_of_unit_tile_loops`).
3. Set up a checker preview cleanly:
   - **Honest v1 boundary:** Generating Blender's built-in procedural `UV_GRID` or `COLOR_GRID` image datablocks without an image file on disk, and switching the 3D Viewport shading mode to `MATERIAL` (`Material Preview`), are `not_supported` via v1 typed tools.
   - If the user provides a local checker texture path on disk, create a temporary material via `scenesmith.create_material` (`name: "SM_UV_Checker_Preview"`, `preset: "PRINCIPLED"`), link the checker image via `scenesmith.connect_texture` (`role: "BASE_COLOR"`, `colorspace: "sRGB"`), and assign it via `scenesmith.assign_material` (`slot_index: 0`) — after recording the original material name or saving a checkpoint!
   - If no local checker image exists on disk, guide the user to create a `Color Grid` image in Blender's Image/UV Editor (`New -> Generated Type: Color Grid`) and preview it in `Material Preview` (`Z -> Material Preview`).
4. Optionally configure a camera (`create_camera`) and test render (`configure_render` + `render_scene` dry-run -> confirm) to inspect checker squares across curved surfaces.
5. Restore original material assignments (`assign_material`) once inspection finishes.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` — record original `materials` slots and `uv_layers`.
- `scenesmith.audit_uvs` — run quantitative UV distortion and coverage checks.
- `scenesmith.create_material` / `scenesmith.connect_texture` / `scenesmith.assign_material` — build and temporarily assign a local checker image material.
- `scenesmith.save_checkpoint` — snapshot original material assignments before temporary swap.

## Safety and rollback
- Never overwrite multi-material face assignments blindly; `assign_material` replaces slot `0` (or `slot_index`), so save a checkpoint (`scenesmith.save_checkpoint`) before swapping slots on multi-material meshes.

## Validation checklist
- Original material slot list was recorded or checkpointed before preview assignment.
- `audit_uvs` reports `zero_area_uv_faces: 0` and balanced `texel_density_max_min_ratio`.
- User knows to switch Viewport Shading to `Material Preview` (or run an approved render) to inspect checker uniformity.

## Example request
"Check `Barrel_Wood` for UV distortion—run a UV audit and hook up `G:/assets/textures/uv_checker.png` as a temporary preview material."

---
name: texture-bake-workflow
description: Orchestrate end-to-end texture baking preparation, guide manual Cycles Bake execution in Blender UI, and connect baked maps back to materials.
---

## When to use
Use this skill when transferring high-poly sculpted/beveled detail or procedural shading onto a game-ready low-poly mesh via Cycles texture baking (`Normal`, `AO`, `Diffuse`, `Roughness`), then wiring and verifying the baked image files.

## Required inputs
- Low-poly target object (`<Asset>_Low`) and optional high-poly source (`<Asset>_High`).
- Desired bake maps (`Normal`, `AO`, `Combined`, etc.), resolution, and local output directory where the user will save baked `.png`/`.exr` textures.

## Workflow
1. Verify connectivity with `scenesmith.ping` and execute preflight checks (see `texture-bake-preflight`: `inspect_object`, `audit_mesh`, `recalculate_normals`, `audit_uvs`).
2. Prepare low-poly UVs if missing or overlapping: `scenesmith.unwrap_uvs` (`SMART_PROJECT` or seam-driven `ANGLE_BASED`) and `scenesmith.pack_uvs` (`margin: 0.02–0.03` for 2K bleed margin).
3. Switch render engine to Cycles using `scenesmith.configure_render` (`engine: "CYCLES"`, `samples: 32–64`) and ensure the low-poly mesh has a Principled material (`scenesmith.create_material` + `scenesmith.assign_material`).
4. **Honest v1 boundary — Manual Cycles Bake step:** Creating an unsaved blank `Image` datablock (`bpy.data.images.new`), selecting an unlinked `ShaderNodeTexImage` target node, setting `Bake Type` / `Selected to Active` / `Max Ray Distance` / `Extrusion`, running `Bake`, and saving the baked image to disk are `not_supported` via v1 typed tools. Guide the user step-by-step in Blender's Shader Editor and `Render Properties -> Bake`:
   - Add an unlinked `Image Texture` node (`New -> 2048x2048`, `Non-Color` for Normal/AO/Roughness, `sRGB` for Diffuse) and keep it selected.
   - Enable `Selected to Active`, set `Extrusion` (`0.01–0.05m` matching prop scale) and `Max Ray Distance` (`0.05–0.1m`), click `Bake`, and `Image -> Save As` to disk.
5. Once the user saves the baked image files to disk, link them into the low-poly material via `scenesmith.connect_texture` (`role: "NORMAL"`/`"ROUGHNESS"`/`"BASE_COLOR"`) and verify via `scenesmith.inspect_node_tree` and `scenesmith.get_project_dependencies`.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.audit_mesh` / `scenesmith.audit_uvs` — verify geometry, scale, normals, and `[0, 1]` non-overlapping UVs.
- `scenesmith.unwrap_uvs` / `scenesmith.pack_uvs` — build bleed-padded bake UVs if needed.
- `scenesmith.configure_render` — set `engine: "CYCLES"` and bake sample count.
- `scenesmith.create_material` / `scenesmith.assign_material` — ensure target low-poly material exists.
- `scenesmith.connect_texture` — wire saved baked image files from disk into `NORMAL`/`ROUGHNESS`/`BASE_COLOR`.
- `scenesmith.inspect_node_tree` / `scenesmith.get_project_dependencies` — verify final shader links and image paths.

## Safety and rollback
- Save a checkpoint (`scenesmith.save_checkpoint`) before baking or modifying low-poly UVs/materials.
- Remember Blender discards unsaved baked images on close; remind the user to `Image -> Save As` immediately after baking, before calling `connect_texture`.

## Validation checklist
- Cycles is configured and low-poly mesh passes `audit_uvs` (`out_of_unit_tile_loops: 0`).
- User has explicit `Extrusion`, `Max Ray Distance`, and `Non-Color`/`sRGB` settings for the manual Bake step.
- After saving baked files to disk, `connect_texture` and `get_project_dependencies` verify `exists: true` and correct colorspaces.

## Example request
"Walk me through baking normal and roughness maps from `Anvil_High` onto `Anvil_Low`, prep the Cycles/UV setup, and wire the saved PNGs afterward."

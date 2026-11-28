---
name: scene-overview
description: Capture a fast read-only inventory of scene health, object counts, render settings, units, and collections before starting edits.
---

## When to use
Use this skill at the start of any Blender session, before planning edits, or when taking over an unfamiliar `.blend` file. It establishes connectivity, active camera/engine state, unit scale, and baseline warnings without mutating scene data.

## Required inputs
- Running Blender session with the SceneSmith bridge started (`3D View -> Sidebar (N) -> SceneSmith -> Start Bridge`).
- Optional filter criteria if narrowing a large scene (`type_filter`, `collection`, or `name_contains`).

## Workflow
1. Verify bridge health with `scenesmith.ping` and confirm enabled tool categories and Blender version via `scenesmith.get_capabilities`.
2. Pull the top-level scene snapshot using `scenesmith.get_scene_summary` (or read `scenesmith://scene/summary`). Note `object_count`, `object_counts_by_type`, `active_camera`, `render_engine`, `units`, and `warnings` (such as unapplied scale or missing images).
3. Map the collection tree via `scenesmith.inspect_collections` to spot hidden collections (`hide_viewport`, `hide_render`) or unorganized root objects.
4. Page through objects with `scenesmith.list_objects` (`limit` up to `200`, incrementing `offset` when `total > limit`) or inspect `scenesmith://scene/objects` to locate hero meshes, lights, and cameras.
5. Check external asset links with `scenesmith.get_project_dependencies` if `warnings` flags missing image paths.
6. Report a concise scene brief (counts, active camera, unit system, warnings) and recommend the next targeted inspection or cleanup skill.

## Tool mapping
- `scenesmith.ping` — verify bridge status, Blender version, and active `.blend` filepath.
- `scenesmith.get_capabilities` — confirm `supported_operations`, `category_gates`, and `available_render_engines`.
- `scenesmith.get_scene_summary` / `scenesmith://scene/summary` — retrieve scene counts, engine, units, frame range, and warnings.
- `scenesmith.inspect_collections` — inspect hierarchical collection tree and visibility flags.
- `scenesmith.list_objects` / `scenesmith://scene/objects` — paginate objects (`offset` 0..10000, `limit` 1..200) with optional filters.
- `scenesmith.get_project_dependencies` — verify external image, library, and font paths.

## Safety and rollback
- Strictly read-only; no scene mutation or confirmation tokens required.
- Failure mode: if `scenesmith.ping` fails, stop and ask the user to start the bridge inside Blender rather than guessing scene state.
- Failure mode: for scenes exceeding 200 objects, iterate `offset` until `offset + len(items) >= total` to avoid blind spots.

## Validation checklist
- Bridge responds `ok: true` with matching `protocol_version`.
- Active camera, render engine, resolution, and unit `scale_length` are recorded.
- All warnings from `get_scene_summary` (unapplied scale, missing camera, missing textures) are surfaced to the user.

## Example request
"Give me a complete overview of the currently open Blender scene, including collection structure, unit settings, and any warnings before we start modeling."

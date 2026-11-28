---
name: collection-organizer
description: Audit Blender's collection hierarchy and cleanly move objects into structured collections with dry-run confirmation.
---

## When to use
Use this skill when objects sit loose in the root `Scene Collection`, when preparing a scene for handoff or rendering (`Geo`, `Lights`, `Cameras`, `Collision`, `Helpers`), or when visibility mismatches across collections cause missing objects in renders.

## Required inputs
- Desired collection taxonomy (e.g., `Architecture`, `Props`, `Lighting`, `Cameras`, `Archive`).
- Target object-to-collection mapping (bounded to 1–200 moves per `organize_collections` call).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect current scene counts via `scenesmith.get_scene_summary`.
2. Call `scenesmith.inspect_collections` to map the full tree (`name`, `hide_viewport`, `hide_render`, `objects`, `children`).
3. List all objects with `scenesmith.list_objects` (`limit: 200`, paginating `offset`) to identify objects linked to multiple collections or stranded in `Scene Collection`.
4. Build a deterministic `moves` dictionary (`{object_name: target_collection}`) for up to 200 objects; set `create_missing: true` if new top-level collections are needed.
5. Call `scenesmith.organize_collections` without `confirm_token` to generate the dry-run preview (`from_collections` -> `to_collection` and newly created collections).
6. Present the preview to the user (and optionally recommend `scenesmith.save_checkpoint` beforehand). After approval, call `scenesmith.organize_collections` with the returned `confirm_token`.
7. Re-run `scenesmith.inspect_collections` to verify every object landed in its intended collection.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.get_scene_summary` — check total object and collection counts.
- `scenesmith.inspect_collections` — read collection hierarchy and visibility flags.
- `scenesmith.list_objects` — enumerate objects and existing collection memberships.
- `scenesmith.save_checkpoint` — save a versioned `.blend` backup before large reorganizations.
- `scenesmith.organize_collections` — preview and execute object-to-collection moves (`1..200` per batch).

## Safety and rollback
- `organize_collections` requires dry-run preview and single-use `confirm_token` (120s TTL, scene-state bound).
- Note limitation: `organize_collections` creates missing collections at scene root and moves objects into `to_collection`, but nested sub-collection reparenting, deleting empty collections, and toggling `hide_viewport`/`hide_render` on collections are `not_supported` via v1 tools—guide the user in Blender's Outliner for those steps.
- Failure mode: if the scene changes between dry-run and commit (`SCENE_STATE_CHANGED`), re-run dry-run to obtain a fresh token.

## Validation checklist
- No hero, camera, or light objects remain unintentionally stranded in `Scene Collection`.
- Dry-run plan was reviewed and committed with a valid `confirm_token`.
- Post-commit `inspect_collections` confirms expected membership.

## Example request
"Organize all lights into `Lighting`, cameras into `Cameras`, and mesh props into `Props`, showing me the plan before moving anything."

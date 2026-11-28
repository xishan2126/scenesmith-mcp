---
name: brief-to-blockout
description: Translate a text design brief and target dimensions into a proportional 3D primitive blockout organized in a dedicated Blender collection.
---

## When to use
Use this skill at the beginning of a modeling task when turning a concept description, furniture spec, prop list, or environment layout into an accurate spatial blockout before detailed modeling.

## Required inputs
- Design brief describing parts, overall bounding dimensions (meters), primary silhouette, and orientation (`+Y` forward / `+Z` up).
- Target collection name (e.g., `Blockout_Asset`).

## Workflow
1. Verify connectivity with `scenesmith.ping`, check units via `scenesmith.get_scene_summary`, and inspect existing objects with `scenesmith.list_objects` so new blockout pieces avoid overlap or naming collisions.
2. Decompose the brief into major massing volumes using supported primitives (`CUBE`, `UV_SPHERE`, `ICO_SPHERE`, `CYLINDER`, `CONE`, `PLANE`, `TORUS`).
3. Create the ground/footprint reference or core mass first via `scenesmith.create_primitive` (`size` `0.001..1000.0`, `segments` `3..128`, explicit `location`, `rotation_deg`, `scale`, and `collection`). Remember: `CUBE` and `CYLINDER` use `size` as full width/depth/height (`radius = size/2`), and `PLANE` uses `size/2` radius—verify resulting `dimensions` in the response!
4. Add secondary structural forms (`create_primitive`) and repeated elements (`scenesmith.duplicate_object` with `offset` or `scenesmith.add_modifier` with `ARRAY`/`MIRROR`).
5. Fine-tune spatial alignment with `scenesmith.transform_object` (`SET` or `OFFSET` in `WORLD` or `LOCAL` space).
6. Add a framing camera (`scenesmith.create_camera`) and basic key light (`scenesmith.create_light`) if visual review is requested, and inspect each piece with `scenesmith.inspect_object` to confirm total bounding envelope.

## Tool mapping
- `scenesmith.ping` / `scenesmith.get_scene_summary` — verify connection, units, and scene state.
- `scenesmith.list_objects` — avoid name and spatial collisions.
- `scenesmith.create_primitive` — instantiate massing primitives (`CUBE`, `UV_SPHERE`, `ICO_SPHERE`, `CYLINDER`, `CONE`, `PLANE`, `TORUS`).
- `scenesmith.duplicate_object` — clone repeated blockout parts with `linked` option and `offset`.
- `scenesmith.transform_object` — position, rotate (degrees), and proportion parts in `WORLD` or `LOCAL` space.
- `scenesmith.add_modifier` — add `MIRROR` or `ARRAY` for symmetric/repeating massing.
- `scenesmith.inspect_object` — verify exact `dimensions` and `location`.

## Safety and rollback
- Save a checkpoint (`scenesmith.save_checkpoint`) before or after blockout completion.
- Note limitation: non-uniform scaling during blockout (`scale != [1,1,1]`) leaves unapplied scale on the mesh; flag parts that need manual `Ctrl+A -> Apply Scale` in Blender before beveling or UV unwrapping.

## Validation checklist
- All blockout parts reside in the target collection with descriptive names (`Blk_*`).
- Overall width, depth, and height match the brief within expected tolerance.
- Floor-resting objects sit cleanly at `Z >= 0` without unintended interpenetration.

## Example request
"Create a blockout for a 1.8m x 0.8m x 0.75m industrial workbench with four legs, a thick top slab, and an overhead shelf in a `Blockout_Workbench` collection."

---
name: material-variation-system
description: Create consistent multi-colorway material variants using shared presets, SceneSmith's PBR_COLOR_VARIANT node group, and deterministic naming. Use for product colorways and modular asset skins.
---

## When to use
Use this skill when a product family, character outfit, or prop kit needs 2+ cohesive material variants (e.g., Midnight Black, Sage Green, Warm Terracotta) sharing physical roughness/coat behavior. Do not use for debugging a single broken material (`shader-node-debug`).

## Required inputs
- Base material or physical preset (`PRINCIPLED`, `PLASTIC`, `METAL`, `FABRIC`) and shared roughness/metallic/coat specs.
- List of variant names and exact RGB colorways (`[R, G, B]` `0..1`), plus which object(s) receive each variant.

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect existing materials/objects via `scenesmith.list_objects` and `scenesmith.inspect_object`.
2. Establish the shared physical baseline (e.g. `roughness: 0.35`, `coat_weight: 0.4`), and create each named variant consistently (`Mat_<Asset>_<Variant>`) via `scenesmith.create_material` + `scenesmith.configure_principled`.
3. Where HSV/tint variation over a shared shader setup is desired, instantiate `scenesmith.create_node_group` (`group_type: "PBR_COLOR_VARIANT"`, `target_name: <material_name>`) so hue/saturation/value tweaks stay parameterized cleanly.
4. Assign variants to target objects with `scenesmith.assign_material` and validate every variant graph with `scenesmith.inspect_node_tree`.
5. Run `scenesmith.validate_scene` (`profile: "HANDOFF"`) to confirm no dangling or empty slots remain.

## Tool mapping
- `scenesmith.ping` / `scenesmith.list_objects` / `scenesmith.inspect_object` — inventory objects and slots.
- `scenesmith.create_material` / `scenesmith.configure_principled` — build consistent variant baselines.
- `scenesmith.create_node_group` (`PBR_COLOR_VARIANT`) — insert reusable color-variation shader group.
- `scenesmith.assign_material` / `scenesmith.inspect_node_tree` — assign and inspect each variant.
- `scenesmith.validate_scene` — verify clean material slot assignment.

## Safety and rollback
- Follow consistent naming (`Mat_<Asset>_<Colorway>`) so downstream lookdev and export tools can match variants predictably.
- **Failure modes:** Changing `roughness` or `IOR` inconsistently across colorways breaks visual continuity within a product line; unused test materials bloat the `.blend` file.

## Validation checklist
- [ ] Every requested colorway exists with consistent naming and matching physical roughness/IOR.
- [ ] `scenesmith.inspect_node_tree` confirms `output_connected: true` on all variants.
- [ ] Target objects have zero empty material slots.

## Example request
"Create three satin ceramic colorways (`Mat_Mug_Ivory`, `Mat_Mug_Sage`, `Mat_Mug_Terracotta`) with roughness `0.28` and assign them to `Mug_A`, `Mug_B`, and `Mug_C`."

---
name: glass-material
description: Set up refractive glass, acrylic, crystal, or translucent lens materials with calibrated IOR, transmission weight, roughness, and render-engine caveats. Use for windows, bottles, lenses, and transparent parts.
---

## When to use
Use this skill for refractive or clear transmissive materials such as architectural window panes, beverage bottles, optical lenses, and acrylic displays. Do not use for opaque glossy plastics (use `plastic-material`) or cutout alpha cards (use `pbr-material-setup` with `ALPHA`).

## Required inputs
- Material type and physical medium (`Crown Glass` IOR `1.52`, `Acrylic/PMMA` IOR `1.49`, `Water` IOR `1.333`, `Crystal/Flint` IOR `1.62`, `Diamond` IOR `2.417`).
- Target object name(s), tint color, and frosted roughness (`0.0–0.25`).
- Target render engine (`CYCLES` vs `BLENDER_EEVEE`).

## Workflow
1. Verify connectivity with `scenesmith.ping` and inspect the target mesh via `scenesmith.inspect_object` and `scenesmith.audit_mesh`.
2. Check thickness modeling: solid refractive glass (bottles, lenses) needs closed manifold thickness or a `SOLIDIFY` modifier (`scenesmith.add_modifier` with `SOLIDIFY`, `thickness: 0.002–0.01 m`) unless the mesh intentionally uses thin-sheet glass. Check outward normals with `scenesmith.recalculate_normals`.
3. Create the glass shader via `scenesmith.create_material` (`preset: "GLASS"`), then dial `ior`, `transmission_weight` (`0.95–1.0`), `roughness` (`0.0–0.15`), and subtle `base_color` tint (keep near `[0.95, 0.98, 0.98]` for clear glass) using `scenesmith.configure_principled`.
4. Assign via `scenesmith.assign_material` and verify via `scenesmith.inspect_node_tree`.
5. Check render settings via `scenesmith.get_scene_summary`: if using `BLENDER_EEVEE`, warn the user to enable raytraced refraction/transmission in Material & Render properties; if using `CYCLES`, recommend checking transmission bounces (`>= 8–12`) manually in Light Paths (`not_supported` in `configure_render` v0.1.0).

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.inspect_object` / `scenesmith.audit_mesh` / `scenesmith.recalculate_normals` — check geometry thickness and normals.
- `scenesmith.add_modifier` (`SOLIDIFY`) — add physical thickness to single-walled glass shells when needed.
- `scenesmith.create_material` (`preset: "GLASS"`) / `scenesmith.configure_principled` / `scenesmith.assign_material` — build refractive shader.
- `scenesmith.inspect_node_tree` / `scenesmith.get_scene_summary` — validate shader and render engine compatibility.

## Safety and rollback
- Never judge refractive glass on a flat single-sided plane without `Thin Wall` or `SOLIDIFY`, as thick-volume refraction bends background rays unrealistically.
- **Failure modes:** `base_color` too dark or saturated turns thick glass black; low Cycles transmission bounces cause black internal reflections; inverted normals invert refraction angles.

## Validation checklist
- [ ] `transmission_weight` is near `1.0`, `metallic` is `0.0`, and `ior` matches the chosen medium (`1.33..2.42`).
- [ ] Glass geometry has consistent outward normals and appropriate thickness.
- [ ] Render engine caveats (`CYCLES` bounces vs `BLENDER_EEVEE` screen/raytraced refraction) are communicated.

## Example request
"Create a clear borosilicate glass material (`IOR 1.47`, `roughness 0.02`) and apply it to `Lab_Beaker`, checking wall thickness."

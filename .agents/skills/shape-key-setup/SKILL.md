---
name: shape-key-setup
description: "Lock mesh topology, resolve modifiers, and audit export readiness before guiding manual Shape Key sculpting and drivers in Blender."
---

## When to use
Use this skill before creating facial blendshapes, corrective joint morphs, or flexing/damage states where vertex count and vertex index order must stay frozen across all shape keys.

## Required inputs
- Target mesh object name and planned morph targets (e.g., `Basis`, `Blink_L`, `Blink_R`, `Smile`, `Brow_Down`).
- Downstream destination (Blender animation render vs `GLTF`/`FBX` morph-target export).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary`.
2. Inspect the target mesh via `scenesmith.inspect_object` and `scenesmith.audit_mesh`:
   - Check modifier stack: **any modifier that alters vertex count (`MIRROR`, `BEVEL`, `SOLIDIFY`, `BOOLEAN`, `DECIMATE`) cannot be applied cleanly once Shape Keys exist**, and unapplied `MIRROR` prevents asymmetric `Blink_L`/`Blink_R` keys!
   - Verify manifold topology, zero loose vertices, and clean outward normals (`scenesmith.recalculate_normals`).
3. Resolve topology-changing modifiers *before* creating shape keys: preview impact via `scenesmith.apply_modifier` (dry-run + `confirm_token`) for `MIRROR` or `BEVEL` so base vertex order is final, while keeping `ARMATURE` and `SUBSURF` live below/around deformation.
4. Save a clean pre-shapekey `.blend` checkpoint via `scenesmith.save_checkpoint`.
5. **Manual Shape Key Authoring (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not create `Shape Keys`, sculpt morph offsets, key shape-key `Value` sliders, or wire bone drivers. Instruct the user clearly to add `Basis` first in `Object Data Properties -> Shape Keys`, add each target key (`+`), sculpt/move vertices in `Edit/Sculpt Mode` with `Basis` untouched, test `Value` (`0.0–1.0`), and use `Symmetrize` / `New Shape from Mix` if splitting `.L`/`.R` masks.
6. After authoring shape keys, run `scenesmith.validate_scene` (`GAME_EXPORT` or `GENERAL`) and check `scenesmith.export_asset` options (`GLTF`/`FBX` support morph targets only when topology-changing modifiers aren't stacked incompatibly).

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Topology & modifier audit | `scenesmith.inspect_object`, `scenesmith.audit_mesh` | Catch unapplied `MIRROR`/`BEVEL`/`DECIMATE` |
| Freeze base topology | `scenesmith.apply_modifier`, `scenesmith.recalculate_normals` | Dry-run + `confirm_token` before shape keys |
| Checkpoint guard | `scenesmith.save_checkpoint` | Lock clean `Basis` topology |
| Shape Key creation & keying | Manual in Blender UI (`not_supported`) | Add `Basis` + morphs in Shape Keys panel |

## Safety and rollback
- Always save a `.blend` checkpoint via `scenesmith.save_checkpoint` both *before* applying `MIRROR` and *immediately after* finalizing base topology prior to sculpting morphs.
- Never run `scenesmith.merge_vertices` or `apply_modifier` after shape keys exist—modifying vertex indices corrupts or blocks shape keys.
- **Failure modes:** Accidentally sculpting on `Basis` instead of the new key (shifting the entire neutral face), leaving `MIRROR` unapplied and failing `GLTF`/`FBX` morph export, or `DECIMATE` modifier stripping all shape keys on export.

## Validation checklist
- [ ] `scenesmith.audit_mesh` passes with clean normals and zero loose vertices.
- [ ] Topology-altering modifiers (`MIRROR`, `BEVEL`, `SOLIDIFY`) are resolved prior to shape key creation.
- [ ] Clean pre-morph checkpoint saved via `scenesmith.save_checkpoint`.
- [ ] Export format (`GLTF`/`FBX`) verified via `scenesmith.validate_scene` (`GAME_EXPORT`).

## Example request
"Audit `Character_Head` before I add facial shape keys—check if `MIRROR` needs applying, verify mesh health, and save a clean checkpoint."

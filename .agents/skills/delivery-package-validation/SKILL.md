---
name: delivery-package-validation
description: Run final pre-delivery audits across scene health, naming, dependencies, checkpoints, and exported files before client handoff or archival. Use as the last gate before shipping a project.
---

## When to use
Use this skill at the very end of a production task before handing off a `.blend` project, `.glb`/`.fbx`/`.stl`/`.usd` asset export, or render package to a client, team member, or repository.

## Required inputs
- Delivery format(s) expected (`.blend` handoff, game export `.glb`/`.fbx`, `.stl`, `.usd`, or rendered stills) and expected output path(s).

## Workflow
1. Verify bridge connection with `scenesmith.ping` and query `scenesmith.get_scene_summary` to confirm active file state (`is_dirty`, `filepath`, units, frame range).
2. Audit Outliner and naming cleanliness via `scenesmith.inspect_collections` and `scenesmith.list_objects` (check for leftover `Cube.003`, temporary camera/helper clutter, or unapplied non-unit scale).
3. Check all external assets via `scenesmith.get_project_dependencies`: confirm zero missing (`exists: false`) image textures, fonts, or linked `.blend` libraries, and note whether external images should be packed (`File -> External Data -> Pack Resources`) or copied into an adjacent `textures/` folder.
4. Run `scenesmith.validate_scene` with the matching delivery profile (`HANDOFF`, `GAME_EXPORT`, `PRINT_3D`, or `RENDER_READY`).
5. Verify any requested outputs explicitly:
   - For `.blend` handoff: save a clean versioned checkpoint via `scenesmith.save_checkpoint` and confirm `saved: true` and `size_bytes > 0`.
   - For renders: check `scenesmith.get_render_status` to confirm output file exists.
   - For exports: confirm `export_asset` returned `exported: true` and non-zero `size_bytes`, and advise the user to do a quick clean-scene re-import smoke test in the target viewer/engine.

## Tool mapping
- `scenesmith.ping` — verify bridge status.
- `scenesmith.get_scene_summary` / `scenesmith.inspect_collections` / `scenesmith.list_objects` — audit hierarchy, scale, and clutter.
- `scenesmith.get_project_dependencies` — audit all external images, fonts, and libraries.
- `scenesmith.validate_scene` — run `HANDOFF` / `GAME_EXPORT` / `PRINT_3D` / `RENDER_READY` gate.
- `scenesmith.save_checkpoint` / `scenesmith.get_render_status` — persist clean checkpoint and verify outputs.

## Safety and rollback
- Never mark a delivery package "verified" if `validate_scene` has `fail` findings, `get_project_dependencies` shows missing unpacked files, or any output file was not confirmed on disk.
- **Failure modes:** Handing off an unsaved or dirty `.blend` with absolute paths pointing to `C:/Users/.../Downloads/`; shipping an export without re-checking material slots and scale.

## Validation checklist
- [ ] `scenesmith.validate_scene` (`HANDOFF` and target delivery profile) has zero `fail` findings.
- [ ] `scenesmith.get_project_dependencies` reports zero missing (`exists: false`) textures, fonts, or libraries.
- [ ] All requested `.blend` checkpoints, exports, and renders are verified on disk with `size_bytes > 0`.
- [ ] Clean re-import / viewer verification step is noted for the recipient.

## Example request
"Do a final delivery validation on my scene—check dependencies, clean naming, save a handoff `.blend` checkpoint, and confirm everything is ready to ship."

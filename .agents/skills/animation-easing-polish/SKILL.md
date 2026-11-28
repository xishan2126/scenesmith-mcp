---
name: animation-easing-polish
description: "Refine keyframe interpolation modes, hold beats, and motion arcs via SceneSmith, while guiding manual Graph Editor handle tuning."
---

## When to use
Use this skill when an animated object feels robotic, floats through holds, or lacks anticipation/settle, and you want to polish timing and interpolation cleanly.

## Required inputs
- Animated object name(s) and current frame range / FPS.
- Desired motion feel (snappy mechanical ease-out, constant linear conveyor, stepped stop-motion, or organic ease-in-out).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities` (inspect allowed interpolation options in `set_keyframes`), and `scenesmith.get_scene_summary`.
2. Inspect the animated object and timeline settings via `scenesmith.inspect_object` and `scenesmith.set_frame_range` (confirm `fps` and start/end bounds match target playback speed).
3. Polish broad timing and interpolation using `scenesmith.set_keyframes`:
   - Add **anticipation** (`2–4` frames before main move, slight `5%–10%` counter-motion) and **overshoot + settle** (`3–6` frames past target, `2%–5%` settle back) as explicit breakdown keyframes.
   - Use `CONSTANT` for crisp stop-motion/pop cuts, `LINEAR` for continuous mechanical conveyors/rotations, and `BEZIER` for eased organic motion.
   - Lock static holds by matching values at start and end frames of the pause.
4. **Manual Graph Editor Polish (`not_supported` in v0.1.0):** SceneSmith v0.1.0 does not expose raw F-Curve tangent handle coordinates, handle types (`VECTOR`, `ALIGNED`, `AUTO_CLAMPED`), or F-Curve modifiers (`Noise`, `Cycles`). Clearly instruct the user when to open Blender's `Graph Editor` (`Shift+O` / `V` for handle types, `Alt+O` smooth, or `Auto Clamped` handles to remove overshoot) for micro-curve sculpting.
5. Run `scenesmith.validate_scene` (`GENERAL`) and save a checkpoint via `scenesmith.save_checkpoint`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Timeline & capability check | `scenesmith.get_capabilities`, `scenesmith.get_scene_summary`, `scenesmith.inspect_object` | Verify FPS and existing object state |
| Breakdowns & interpolation | `scenesmith.set_keyframes`, `scenesmith.set_frame_range` | Add anticipation/settle keys & interpolation mode |
| F-Curve handles & modifiers | Manual in Blender UI (`not_supported`) | Edit Bezier tangents/Noise in Graph Editor |
| Save polished state | `scenesmith.save_checkpoint`, `scenesmith.validate_scene` | Preserve clean versioned checkpoint |

## Safety and rollback
- Always save a `.blend` checkpoint via `scenesmith.save_checkpoint` before inserting breakdown keys so you can revert to clean blocking poses if timing feels cluttered.
- Never double-key dense per-frame curves blindly—keep breakdown spacing clean (`3–6` frames minimum) before manual Graph Editor polish.
- **Failure modes:** Identical adjacent `BEZIER` keys drifting slightly ("overshoot wobble") instead of staying clamped, mismatched FPS (`24` vs `60`) making timings look `2.5x` too fast/slow, or keying all 9 transform channels when only `Z` rotation moves.

## Validation checklist
- [ ] FPS and timeline range verified via `scenesmith.get_scene_summary` / `set_frame_range`.
- [ ] Breakdown keyframes create readable acceleration/deceleration without cluttered redundant keys.
- [ ] Interpolation mode (`BEZIER`, `LINEAR`, `CONSTANT`) matches the physical motion style.
- [ ] Manual Graph Editor handle instructions provided wherever sub-frame tangent shaping is needed.

## Example request
"Polish `Door_Wing` animation over frames 1–48 at 24 fps so it eases smoothly into a 3-degree overshoot bounce before latching shut."

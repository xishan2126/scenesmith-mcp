---
name: looping-animation
description: "Set up seamless looping object or camera animations with matched start/end poses, frame-range offsets, and linear or cyclic guidance."
---

## When to use
Use this skill when building seamless GIFs, game idle loops, rotating fans/gears, or bobbing UI props that must repeat indefinitely without a visible hitch at the loop seam.

## Required inputs
- Target object name(s), motion type (continuous rotation, sinusoidal bob/oscillation, or cyclic path), and loop duration in frames or seconds.
- Frame rate (`24`, `30`, or `60` fps).

## Workflow
1. Run `scenesmith.ping`, `scenesmith.get_capabilities`, and `scenesmith.get_scene_summary` to inspect current FPS and frame range.
2. Inspect the target object's starting transform via `scenesmith.inspect_object`.
3. Set the active playback range with `scenesmith.set_frame_range` (`frame_start=1`, `frame_end=N`, `fps`). **Critical seam rule:** For a seamless `N`-frame loop (e.g., `1..120`), place the closing duplicate/360° keyframe on `frame_end + 1` (`frame 121`), NOT `frame 120`, so frame `1` and frame `120` don't duplicate the exact same pose back-to-back!
4. Insert loop keyframes via `scenesmith.set_keyframes`:
   - **Continuous spin:** `0°` at `frame 1`, `360°` (or `-360°`) at `frame N + 1` using `LINEAR` interpolation.
   - **Oscillating bob/pendulum:** Base pose at `frame 1`, peak at `frame (N/2) + 1`, return to exact base pose at `frame N + 1` using `BEZIER` (and note manual tangent matching below).
5. **Manual Cyclic Tangents (`not_supported` in v0.1.0):** For `BEZIER` loops (oscillations), standard auto-handles flatten velocity at `frame 1` and `frame N + 1`, which creates a slight pause unless a `Cycles` F-Curve modifier (`Repeat Motion`) or matched linear slopes are applied in Blender's `Graph Editor`. Inform the user cleanly when a `Cycles` F-Curve modifier is needed for smooth sinusoidal velocity across the boundary.
6. Save a checkpoint via `scenesmith.save_checkpoint` and optionally preview `frame 1` and `frame N` via `scenesmith.render_scene`.

## Tool mapping
| Step | Tool | Notes |
|---|---|---|
| Range & FPS setup | `scenesmith.set_frame_range`, `scenesmith.get_scene_summary` | Lock exact `1..N` exportable loop span |
| Seam-safe keyframes | `scenesmith.set_keyframes`, `scenesmith.inspect_object` | Key closing pose at `frame_end + 1` |
| Cyclic F-Curves | Manual in Blender UI (`not_supported`) | Add `Cycles` modifier in Graph Editor for Bezier loops |
| Save & verify | `scenesmith.save_checkpoint`, `scenesmith.validate_scene` | Preserve clean pre-bake loop |

## Safety and rollback
- Save a `.blend` checkpoint via `scenesmith.save_checkpoint` before applying `set_keyframes` across existing animations.
- Verify no stray keyframes exist beyond `frame_end + 1` that could pull tangents asymmetrically.
- **Failure modes:** Placing the `360°` / start pose at `frame_end` instead of `frame_end + 1` (causing a 2-frame stutter every loop), using `BEZIER` instead of `LINEAR` on continuous fan/gear spins (causing speed pulsing), or uneven half-cycle spacing.

## Validation checklist
- [ ] Closing matching keyframe sits at `frame_end + 1` while `frame_end` stays `N`.
- [ ] Continuous spins use `LINEAR` interpolation with exact `±360°` multiples.
- [ ] Oscillating `BEZIER` loops include Graph Editor `Cycles` modifier guidance if smooth boundary velocity is needed.
- [ ] Checkpoint saved via `scenesmith.save_checkpoint`.

## Example request
"Create a seamless 4-second looping hover and spin animation on `Loot_Crystal` at 30 fps (frames 1 to 120) without a hitch at the seam."

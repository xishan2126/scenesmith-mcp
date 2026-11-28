"""Typed keyframe and frame-range animation operations."""

from __future__ import annotations

import math
from typing import Any

import bpy

from ..bridge.protocol import BridgeProtocolError
from ._helpers import check_not_busy, get_object, push_undo

SUPPORTED_CHANNELS = {"location", "rotation_euler", "scale"}
SUPPORTED_INTERPOLATION = {"BEZIER", "LINEAR", "CONSTANT"}


def _set_fcurve_interpolation(obj: bpy.types.Object, data_path: str, interpolation: str) -> bool:
    anim = getattr(obj, "animation_data", None)
    action = getattr(anim, "action", None)
    if action is None:
        return False

    fcurves = getattr(action, "fcurves", None)
    if fcurves is not None:
        updated = False
        for fc in fcurves:
            if fc.data_path == data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = interpolation
                updated = True
        return updated

    # Blender 5.x slotted action layers/strips channelbag support
    layers = getattr(action, "layers", None)
    slot = getattr(anim, "action_slot", None)
    if layers and slot is not None:
        for layer in layers:
            for strip in getattr(layer, "strips", []):
                if hasattr(strip, "channelbag"):
                    bag = strip.channelbag(slot)
                    if bag is not None:
                        for fc in bag.fcurves:
                            if fc.data_path == data_path:
                                for kp in fc.keyframe_points:
                                    kp.interpolation = interpolation
                        return True
    return False


def op_set_keyframes(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    obj = get_object(args.get("object_name", ""))
    channel = str(args.get("channel", "location"))
    if channel not in SUPPORTED_CHANNELS:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported channel '{channel}'. Allowed: {sorted(SUPPORTED_CHANNELS)}.",
        )

    interpolation = str(args.get("interpolation", "BEZIER")).upper()
    if interpolation not in SUPPORTED_INTERPOLATION:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported interpolation '{interpolation}'. Allowed: {sorted(SUPPORTED_INTERPOLATION)}.",
        )

    keyframes = args.get("keyframes")
    if not isinstance(keyframes, list) or not keyframes or len(keyframes) > 100:
        raise BridgeProtocolError("VALIDATION_ERROR", "Provide 1 to 100 keyframes.")

    inserted = []
    for entry in keyframes:
        if not isinstance(entry, dict) or "frame" not in entry or "value" not in entry:
            raise BridgeProtocolError("VALIDATION_ERROR", "Each keyframe must contain 'frame' and 'value'.")
        frame = int(entry["frame"])
        if not (-10000 <= frame <= 100000):
            raise BridgeProtocolError("VALIDATION_ERROR", "Frame number out of supported bounds [-10000, 100000].")
        val = entry["value"]
        if not isinstance(val, list) or len(val) != 3:
            raise BridgeProtocolError("VALIDATION_ERROR", "Keyframe 'value' must be a 3-element list.")

        if channel == "rotation_euler":
            obj.rotation_euler = tuple(math.radians(float(v)) for v in val)
        elif channel == "location":
            obj.location = tuple(float(v) for v in val)
        elif channel == "scale":
            obj.scale = tuple(float(v) for v in val)

        obj.keyframe_insert(data_path=channel, frame=frame)
        inserted.append(frame)

    interp_applied = _set_fcurve_interpolation(obj, channel, interpolation)
    undo_ok = push_undo(f"Set {len(inserted)} keyframes on {obj.name}.{channel}")
    return {
        "object_name": obj.name,
        "channel": channel,
        "frames": inserted,
        "interpolation": interpolation,
        "interpolation_applied": interp_applied,
        "undo_available": undo_ok,
    }


def op_set_frame_range(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    scene = bpy.context.scene
    start = int(args.get("frame_start", scene.frame_start))
    end = int(args.get("frame_end", scene.frame_end))
    step = int(args.get("frame_step", scene.frame_step))

    if start < 0 or end <= start or end > 100000:
        raise BridgeProtocolError("VALIDATION_ERROR", "frame_start >= 0, frame_end > frame_start, and frame_end <= 100000 required.")
    if not (1 <= step <= 100):
        raise BridgeProtocolError("VALIDATION_ERROR", "frame_step must be between 1 and 100.")

    scene.frame_start = start
    scene.frame_end = end
    scene.frame_step = step

    if "frame_current" in args and args["frame_current"] is not None:
        cur = int(args["frame_current"])
        if not (start <= cur <= end):
            raise BridgeProtocolError("VALIDATION_ERROR", "frame_current must be within [frame_start, frame_end].")
        scene.frame_current = cur

    if "fps" in args and args["fps"] is not None:
        fps = int(args["fps"])
        if not (1 <= fps <= 240):
            raise BridgeProtocolError("VALIDATION_ERROR", "fps must be between 1 and 240.")
        scene.render.fps = fps

    undo_ok = push_undo("Set frame range")
    return {
        "frame_start": scene.frame_start,
        "frame_end": scene.frame_end,
        "frame_step": scene.frame_step,
        "frame_current": scene.frame_current,
        "fps": scene.render.fps,
        "undo_available": undo_ok,
    }

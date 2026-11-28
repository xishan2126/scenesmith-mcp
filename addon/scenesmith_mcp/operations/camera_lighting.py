"""Typed camera and lighting creation and activation operations."""

from __future__ import annotations

import math
from typing import Any

import bpy
from mathutils import Euler, Vector

from ..bridge.protocol import BridgeProtocolError
from ._helpers import (
    check_not_busy,
    deg_list,
    ensure_object_mode,
    get_object,
    link_object_to_collection,
    push_undo,
    vec3_list,
)

LIGHT_TYPES = {"POINT", "SUN", "SPOT", "AREA"}
CAMERA_TYPES = {"PERSP", "ORTHO"}


def _point_at(obj: bpy.types.Object, target: Vector) -> None:
    direction = target - obj.location
    if direction.length > 1e-6:
        rot_quat = direction.to_track_quat("-Z", "Y")
        obj.rotation_euler = rot_quat.to_euler("XYZ")


def op_create_camera(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()

    name = str(args.get("name") or "SceneSmith_Camera")[:64]
    cam_type = str(args.get("camera_type", "PERSP")).upper()
    if cam_type not in CAMERA_TYPES:
        raise BridgeProtocolError("VALIDATION_ERROR", f"camera_type must be in {sorted(CAMERA_TYPES)}.")

    lens = float(args.get("lens", 50.0))
    if not (5.0 <= lens <= 500.0):
        raise BridgeProtocolError("VALIDATION_ERROR", "lens must be between 5.0 and 500.0 mm.")

    ortho_scale = float(args.get("ortho_scale", 6.0))
    if not (0.1 <= ortho_scale <= 1000.0):
        raise BridgeProtocolError("VALIDATION_ERROR", "ortho_scale must be between 0.1 and 1000.0.")

    location = args.get("location", [4.0, -4.0, 3.0])
    target_location = args.get("target_location")
    target_object = args.get("target_object")
    set_active = bool(args.get("set_active", True))

    cam_data = bpy.data.cameras.new(name=f"{name}_Data")
    cam_data.type = cam_type
    cam_data.lens = lens
    cam_data.ortho_scale = ortho_scale
    cam_data.clip_start = max(0.001, float(args.get("clip_start", 0.1)))
    cam_data.clip_end = min(100000.0, float(args.get("clip_end", 1000.0)))

    if args.get("use_dof"):
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = max(0.5, min(64.0, float(args.get("fstop", 2.8))))
        if target_object:
            cam_data.dof.focus_object = get_object(target_object)
        elif args.get("focus_distance"):
            cam_data.dof.focus_distance = max(0.05, float(args["focus_distance"]))

    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = Vector([float(v) for v in location])
    col_name = link_object_to_collection(cam_obj, args.get("collection"))

    if target_object:
        tgt = get_object(target_object)
        _point_at(cam_obj, tgt.location)
        if args.get("add_track_constraint", False):
            con = cam_obj.constraints.new(type="TRACK_TO")
            con.target = tgt
            con.track_axis = "TRACK_NEGATIVE_Z"
            con.up_axis = "UP_Y"
    elif target_location is not None:
        _point_at(cam_obj, Vector([float(v) for v in target_location]))
    elif args.get("rotation_deg") is not None:
        cam_obj.rotation_euler = Euler([math.radians(float(v)) for v in args["rotation_deg"]], "XYZ")

    if set_active:
        bpy.context.scene.camera = cam_obj

    undo_ok = push_undo(f"Create camera {cam_obj.name}")
    return {
        "created": True,
        "name": cam_obj.name,
        "camera_type": cam_type,
        "lens": float(cam_data.lens),
        "collection": col_name,
        "location": vec3_list(cam_obj.location),
        "rotation_euler_deg": deg_list(cam_obj.rotation_euler),
        "is_active_camera": bpy.context.scene.camera == cam_obj,
        "undo_available": undo_ok,
    }


def op_create_light(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()

    light_type = str(args.get("light_type", "AREA")).upper()
    if light_type not in LIGHT_TYPES:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Unsupported light_type '{light_type}'. Allowed: {sorted(LIGHT_TYPES)}.")

    name = str(args.get("name") or f"SceneSmith_{light_type.title()}")[:64]
    energy = float(args.get("energy", 100.0 if light_type != "SUN" else 3.0))
    if not (0.0 <= energy <= 100000.0):
        raise BridgeProtocolError("VALIDATION_ERROR", "Light energy must be between 0.0 and 100000.0.")

    color = args.get("color", [1.0, 1.0, 1.0])
    if not isinstance(color, list) or len(color) != 3:
        raise BridgeProtocolError("VALIDATION_ERROR", "color must be an [R, G, B] list.")

    light_data = bpy.data.lights.new(name=f"{name}_Data", type=light_type)
    light_data.energy = energy
    light_data.color = tuple(max(0.0, min(1.0, float(c))) for c in color)

    size = float(args.get("size", 1.0))
    if light_type == "AREA":
        light_data.size = max(0.01, min(100.0, size))
    elif light_type in {"POINT", "SPOT"}:
        light_data.shadow_soft_size = max(0.0, min(100.0, size))
    elif light_type == "SUN":
        light_data.angle = math.radians(max(0.1, min(45.0, float(args.get("angle_deg", 1.0)))))

    light_obj = bpy.data.objects.new(name, light_data)
    location = args.get("location", [3.0, -3.0, 4.0])
    light_obj.location = Vector([float(v) for v in location])
    col_name = link_object_to_collection(light_obj, args.get("collection"))

    if args.get("target_location") is not None:
        _point_at(light_obj, Vector([float(v) for v in args["target_location"]]))
    elif args.get("rotation_deg") is not None:
        light_obj.rotation_euler = Euler([math.radians(float(v)) for v in args["rotation_deg"]], "XYZ")

    undo_ok = push_undo(f"Create light {light_obj.name}")
    return {
        "created": True,
        "name": light_obj.name,
        "light_type": light_type,
        "energy": float(light_data.energy),
        "collection": col_name,
        "location": vec3_list(light_obj.location),
        "rotation_euler_deg": deg_list(light_obj.rotation_euler),
        "undo_available": undo_ok,
    }


def op_set_active_camera(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    cam_obj = get_object(args.get("camera_name", ""), expected_type="CAMERA")
    bpy.context.scene.camera = cam_obj
    undo_ok = push_undo(f"Set active camera {cam_obj.name}")
    return {
        "active_camera": bpy.context.scene.camera.name,
        "undo_available": undo_ok,
    }

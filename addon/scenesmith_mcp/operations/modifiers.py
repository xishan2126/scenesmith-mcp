"""Allowlisted typed modifier operations with dry-run confirmation on apply."""

from __future__ import annotations

import math
from typing import Any

import bpy

from ..bridge.protocol import BridgeProtocolError
from ..bridge.timer import get_session_id
from ._helpers import check_not_busy, ensure_object_mode, get_object, push_undo
from .confirmation import confirmation_manager

ALLOWED_MODIFIERS: dict[str, dict[str, tuple[type, Any, Any]]] = {
    "BEVEL": {
        "width": ((int, float), 0.0, 10.0),
        "segments": (int, 1, 16),
        "angle_limit_deg": ((int, float), 0.0, 180.0),
        "limit_method": (str, {"NONE", "ANGLE", "WEIGHT"}, None),
    },
    "SUBSURF": {
        "levels": (int, 0, 4),
        "render_levels": (int, 0, 5),
    },
    "SOLIDIFY": {
        "thickness": ((int, float), -5.0, 5.0),
        "offset": ((int, float), -1.0, 1.0),
    },
    "ARRAY": {
        "count": (int, 1, 100),
        "use_relative_offset": (bool, None, None),
        "use_constant_offset": (bool, None, None),
    },
    "MIRROR": {
        "use_axis_x": (bool, None, None),
        "use_axis_y": (bool, None, None),
        "use_axis_z": (bool, None, None),
        "use_clip": (bool, None, None),
        "merge_threshold": ((int, float), 0.0, 0.1),
    },
    "WEIGHTED_NORMAL": {
        "keep_sharp": (bool, None, None),
        "weight": (int, 1, 100),
    },
    "BOOLEAN": {
        "operation": (str, {"INTERSECT", "UNION", "DIFFERENCE"}, None),
        "solver": (str, {"FLOAT", "EXACT", "MANIFOLD"}, None),
        "object_name": (str, None, None),
    },
    "DECIMATE": {
        "ratio": ((int, float), 0.01, 1.0),
    },
    "TRIANGULATE": {
        "keep_custom_normals": (bool, None, None),
    },
}


def _apply_typed_params(mod: bpy.types.Modifier, mod_type: str, params: dict[str, Any]) -> dict[str, Any]:
    spec = ALLOWED_MODIFIERS[mod_type]
    applied: dict[str, Any] = {}
    for key, val in params.items():
        if key not in spec:
            raise BridgeProtocolError(
                "VALIDATION_ERROR",
                f"Parameter '{key}' is not allowlisted for modifier '{mod_type}'.",
            )
        expected_type, bound_a, bound_b = spec[key]
        if not isinstance(val, expected_type) or (expected_type is int and isinstance(val, bool)):
            raise BridgeProtocolError("VALIDATION_ERROR", f"Invalid type for modifier parameter '{key}'.")
        if isinstance(bound_a, set):
            if val not in bound_a:
                raise BridgeProtocolError("VALIDATION_ERROR", f"Invalid value '{val}' for '{key}'.")
        elif bound_a is not None and bound_b is not None:
            if not (bound_a <= val <= bound_b):
                raise BridgeProtocolError(
                    "VALIDATION_ERROR",
                    f"Parameter '{key}'={val} outside allowed range [{bound_a}, {bound_b}].",
                )

        if mod_type == "BEVEL" and key == "angle_limit_deg":
            mod.angle_limit = math.radians(float(val))
        elif mod_type == "MIRROR" and key in {"use_axis_x", "use_axis_y", "use_axis_z"}:
            idx = {"use_axis_x": 0, "use_axis_y": 1, "use_axis_z": 2}[key]
            mod.use_axis[idx] = bool(val)
        elif mod_type == "BOOLEAN" and key == "object_name":
            mod.object = get_object(val, expected_type="MESH")
        elif mod_type == "BOOLEAN" and key == "solver":
            available = {e.identifier for e in mod.bl_rna.properties["solver"].enum_items}
            mod.solver = val if val in available else next(iter(available))
        else:
            setattr(mod, key, val)
        applied[key] = val
    return applied


def op_add_modifier(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()
    obj = get_object(args.get("object_name", ""), expected_type="MESH")
    mod_type = str(args.get("modifier_type", "")).upper()
    if mod_type not in ALLOWED_MODIFIERS:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported modifier_type '{mod_type}'. Allowed: {sorted(ALLOWED_MODIFIERS)}.",
        )
    mod_name = args.get("modifier_name") or mod_type.title().replace("_", "")
    params = args.get("params") or {}
    if not isinstance(params, dict):
        raise BridgeProtocolError("VALIDATION_ERROR", "Field 'params' must be a JSON object.")

    mod = obj.modifiers.new(name=mod_name, type=mod_type)
    applied_params = _apply_typed_params(mod, mod_type, params)
    undo_ok = push_undo(f"Add modifier {mod.name} on {obj.name}")
    return {
        "object_name": obj.name,
        "modifier_name": mod.name,
        "modifier_type": mod.type,
        "params": applied_params,
        "undo_available": undo_ok,
    }


def op_configure_modifier(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()
    obj = get_object(args.get("object_name", ""))
    mod_name = args.get("modifier_name", "")
    mod = obj.modifiers.get(mod_name)
    if mod is None:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Modifier '{mod_name}' not found on '{obj.name}'.")
    if mod.type not in ALLOWED_MODIFIERS:
        raise BridgeProtocolError("NOT_SUPPORTED", f"Modifier type '{mod.type}' cannot be edited via v1 tools.")
    params = args.get("params") or {}
    if not isinstance(params, dict) or not params:
        raise BridgeProtocolError("VALIDATION_ERROR", "Provide a non-empty 'params' dictionary.")

    applied = _apply_typed_params(mod, mod.type, params)
    undo_ok = push_undo(f"Configure modifier {mod.name} on {obj.name}")
    return {
        "object_name": obj.name,
        "modifier_name": mod.name,
        "modifier_type": mod.type,
        "updated_params": applied,
        "undo_available": undo_ok,
    }


def op_apply_modifier(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()
    obj = get_object(args.get("object_name", ""), expected_type="MESH")
    mod_name = args.get("modifier_name", "")
    mod = obj.modifiers.get(mod_name)
    if mod is None:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Modifier '{mod_name}' not found on '{obj.name}'.")

    before_verts = len(obj.data.vertices)
    before_polys = len(obj.data.polygons)

    confirm_token = args.get("confirm_token")
    if not confirm_token:
        token_info = confirmation_manager.issue(
            operation="apply_modifier",
            args=args,
            session_id=get_session_id(),
        )
        return {
            "requires_confirmation": True,
            "dry_run": {
                "object_name": obj.name,
                "modifier_name": mod.name,
                "modifier_type": mod.type,
                "current_vertices": before_verts,
                "current_polygons": before_polys,
            },
            **token_info,
        }

    confirmation_manager.consume(
        token=confirm_token,
        operation="apply_modifier",
        args=args,
        session_id=get_session_id(),
    )

    bpy.context.view_layer.objects.active = obj
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.modifier_apply(modifier=mod.name)

    undo_ok = push_undo(f"Apply modifier {mod_name} on {obj.name}")
    return {
        "applied": True,
        "object_name": obj.name,
        "modifier_name": mod_name,
        "before_vertices": before_verts,
        "after_vertices": len(obj.data.vertices),
        "before_polygons": before_polys,
        "after_polygons": len(obj.data.polygons),
        "undo_available": undo_ok,
    }

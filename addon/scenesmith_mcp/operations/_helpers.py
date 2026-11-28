"""Shared Blender bpy/bmesh safety helpers for SceneSmith operations."""

from __future__ import annotations

import math
from typing import Any

import bpy

from ..bridge.protocol import BridgeProtocolError


def check_not_busy() -> None:
    """Reject mutations if Blender is currently executing a blocking render job."""
    try:
        if bpy.app.is_job_running("RENDER"):
            raise BridgeProtocolError(
                "BLENDER_BUSY",
                "Blender is currently running a render job. Wait for it to finish before mutating the scene.",
            )
    except AttributeError:
        pass


def push_undo(message: str) -> bool:
    """Create a Blender undo boundary where supported."""
    try:
        bpy.ops.ed.undo_push(message=f"SceneSmith: {message}")
        return True
    except Exception:
        return False


def get_object(name: str, expected_type: str | None = None) -> bpy.types.Object:
    """Look up an object by exact name and optionally verify its Blender type."""
    if not isinstance(name, str) or not name:
        raise BridgeProtocolError("VALIDATION_ERROR", "Object name must be a non-empty string.")
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Object '{name}' was not found in the scene.")
    if expected_type is not None and obj.type != expected_type:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Object '{name}' has type '{obj.type}', expected '{expected_type}'.",
        )
    return obj


def ensure_object_mode() -> None:
    """Switch to OBJECT mode if an active object is currently in another mode."""
    active = bpy.context.view_layer.objects.active
    if active is not None and getattr(active, "mode", "OBJECT") != "OBJECT":
        try:
            with bpy.context.temp_override(object=active, active_object=active):
                bpy.ops.object.mode_set(mode="OBJECT")
        except Exception as exc:
            raise BridgeProtocolError(
                "UNSUPPORTED_CONTEXT",
                f"Cannot switch '{active.name}' from '{active.mode}' to OBJECT mode: {exc}",
            ) from exc


def get_or_create_collection(name: str | None) -> bpy.types.Collection:
    """Return a named collection (creating & linking to scene if needed) or scene root."""
    scene = bpy.context.scene
    if not name:
        return scene.collection
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    return col


def link_object_to_collection(obj: bpy.types.Object, collection_name: str | None) -> str:
    """Link an object exclusively to the target collection."""
    target = get_or_create_collection(collection_name)
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    target.objects.link(obj)
    return target.name


def vec3_list(values: Any) -> list[float]:
    return [round(float(v), 6) for v in values]


def deg_list(euler_rad: Any) -> list[float]:
    return [round(math.degrees(float(v)), 4) for v in euler_rad]

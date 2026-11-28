"""Typed object creation, duplication, transform, rename, collection, and deletion ops."""

from __future__ import annotations

import math
from typing import Any

import bmesh
import bpy
from mathutils import Euler, Vector

from ..bridge.protocol import BridgeProtocolError
from ..bridge.timer import get_session_id
from ._helpers import (
    check_not_busy,
    deg_list,
    ensure_object_mode,
    get_object,
    get_or_create_collection,
    link_object_to_collection,
    push_undo,
    vec3_list,
)
from .confirmation import confirmation_manager

SUPPORTED_PRIMITIVES = {
    "CUBE",
    "UV_SPHERE",
    "ICO_SPHERE",
    "CYLINDER",
    "CONE",
    "PLANE",
    "TORUS",
}


def _build_primitive_bmesh(primitive_type: str, size: float, segments: int) -> bmesh.types.BMesh:
    bm = bmesh.new()
    radius = size / 2.0
    if primitive_type == "CUBE":
        bmesh.ops.create_cube(bm, size=size)
    elif primitive_type == "PLANE":
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=radius)
    elif primitive_type == "UV_SPHERE":
        bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=max(6, segments // 2), radius=radius)
    elif primitive_type == "ICO_SPHERE":
        subdivisions = max(1, min(4, segments // 8))
        bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    elif primitive_type == "CYLINDER":
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=segments,
            radius1=radius,
            radius2=radius,
            depth=size,
        )
    elif primitive_type == "CONE":
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=segments,
            radius1=radius,
            radius2=0.0,
            depth=size,
        )
    elif primitive_type == "TORUS":
        # Create torus parametrically via bmesh grid + spin/verts for zero-context dependency
        major_r = radius * 0.75
        minor_r = radius * 0.25
        u_segs = segments
        v_segs = max(8, segments // 2)
        ring_verts: list[list[bmesh.types.BMVert]] = []
        for i in range(u_segs):
            theta = 2.0 * math.pi * i / u_segs
            cos_t, sin_t = math.cos(theta), math.sin(theta)
            col_verts = []
            for j in range(v_segs):
                phi = 2.0 * math.pi * j / v_segs
                r = major_r + minor_r * math.cos(phi)
                v = bm.verts.new((r * cos_t, r * sin_t, minor_r * math.sin(phi)))
                col_verts.append(v)
            ring_verts.append(col_verts)
        for i in range(u_segs):
            ni = (i + 1) % u_segs
            for j in range(v_segs):
                nj = (j + 1) % v_segs
                bm.faces.new(
                    (ring_verts[i][j], ring_verts[ni][j], ring_verts[ni][nj], ring_verts[i][nj])
                )
    return bm


def op_create_primitive(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()

    primitive_type = str(args.get("primitive_type", "CUBE")).upper()
    if primitive_type not in SUPPORTED_PRIMITIVES:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported primitive_type '{primitive_type}'. Allowed: {sorted(SUPPORTED_PRIMITIVES)}.",
        )

    size = float(args.get("size", 2.0))
    if not (0.001 <= size <= 1000.0):
        raise BridgeProtocolError("VALIDATION_ERROR", "Primitive size must be between 0.001 and 1000.0 meters.")

    segments = int(args.get("segments", 24))
    if not (3 <= segments <= 128):
        raise BridgeProtocolError("VALIDATION_ERROR", "Segments must be between 3 and 128.")

    name = args.get("name") or f"{primitive_type.title().replace('_', '')}"
    location = args.get("location", [0.0, 0.0, 0.0])
    rotation_deg = args.get("rotation_deg", [0.0, 0.0, 0.0])
    scale = args.get("scale", [1.0, 1.0, 1.0])
    collection = args.get("collection")

    bm = _build_primitive_bmesh(primitive_type, size, segments)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector([float(v) for v in location])
    obj.rotation_euler = Euler([math.radians(float(v)) for v in rotation_deg], "XYZ")
    obj.scale = Vector([float(v) for v in scale])

    col_name = link_object_to_collection(obj, collection)
    bpy.context.view_layer.objects.active = obj
    undo_ok = push_undo(f"Create {primitive_type} {obj.name}")

    return {
        "created": True,
        "name": obj.name,
        "primitive_type": primitive_type,
        "collection": col_name,
        "location": vec3_list(obj.location),
        "dimensions": vec3_list(obj.dimensions),
        "vertices": len(mesh.vertices),
        "polygons": len(mesh.polygons),
        "undo_available": undo_ok,
    }


def op_duplicate_object(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()

    src = get_object(args.get("name", ""))
    linked = bool(args.get("linked", False))
    new_name = args.get("new_name") or f"{src.name}_Copy"
    offset = args.get("offset", [0.0, 0.0, 0.0])

    dup = src.copy()
    dup.name = new_name
    if not linked and src.data is not None:
        dup.data = src.data.copy()
    dup.location = src.location + Vector([float(v) for v in offset])

    target_col = src.users_collection[0].name if src.users_collection else None
    col_name = link_object_to_collection(dup, target_col)
    undo_ok = push_undo(f"Duplicate {src.name}")

    return {
        "duplicated": True,
        "source": src.name,
        "name": dup.name,
        "linked": linked,
        "collection": col_name,
        "location": vec3_list(dup.location),
        "undo_available": undo_ok,
    }


def op_rename_objects(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    mapping = args.get("mapping")
    if not isinstance(mapping, dict) or not mapping or len(mapping) > 100:
        raise BridgeProtocolError("VALIDATION_ERROR", "Provide a non-empty mapping of 1 to 100 object renames.")

    plan = []
    for old_name, new_name in mapping.items():
        obj = get_object(old_name)
        if not isinstance(new_name, str) or not new_name.strip():
            raise BridgeProtocolError("VALIDATION_ERROR", f"Invalid target name for '{old_name}'.")
        plan.append({"from": obj.name, "to": new_name.strip()})

    confirm_token = args.get("confirm_token")
    if not confirm_token:
        token_info = confirmation_manager.issue(
            operation="rename_objects",
            args=args,
            session_id=get_session_id(),
        )
        return {
            "requires_confirmation": True,
            "dry_run": {"rename_count": len(plan), "plan": plan},
            **token_info,
        }

    confirmation_manager.consume(
        token=confirm_token,
        operation="rename_objects",
        args=args,
        session_id=get_session_id(),
    )

    renamed = []
    for item in plan:
        obj = get_object(item["from"])
        obj.name = item["to"]
        renamed.append({"from": item["from"], "actual_name": obj.name})

    undo_ok = push_undo(f"Rename {len(renamed)} objects")
    return {"renamed": renamed, "undo_available": undo_ok}


def op_transform_object(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()

    obj = get_object(args.get("name", ""))
    mode = str(args.get("mode", "SET")).upper()
    space = str(args.get("space", "WORLD")).upper()
    if mode not in {"SET", "OFFSET"}:
        raise BridgeProtocolError("VALIDATION_ERROR", "Transform mode must be 'SET' or 'OFFSET'.")
    if space not in {"WORLD", "LOCAL"}:
        raise BridgeProtocolError("VALIDATION_ERROR", "Coordinate space must be 'WORLD' or 'LOCAL'.")

    location = args.get("location")
    rotation_deg = args.get("rotation_deg")
    scale = args.get("scale")

    if location is not None:
        vec = Vector([float(v) for v in location])
        if mode == "SET":
            obj.location = vec
        elif space == "LOCAL":
            obj.location += obj.rotation_euler.to_matrix() @ vec
        else:
            obj.location += vec

    if rotation_deg is not None:
        rad = [math.radians(float(v)) for v in rotation_deg]
        if mode == "SET":
            obj.rotation_euler = Euler(rad, "XYZ")
        else:
            delta = Euler(rad, "XYZ").to_matrix()
            cur = obj.rotation_euler.to_matrix()
            obj.rotation_euler = (cur @ delta if space == "LOCAL" else delta @ cur).to_euler("XYZ")

    if scale is not None:
        svec = Vector([float(v) for v in scale])
        if any(abs(v) < 1e-6 for v in svec):
            raise BridgeProtocolError("VALIDATION_ERROR", "Scale components cannot be zero.")
        if mode == "SET":
            obj.scale = svec
        else:
            obj.scale = Vector((obj.scale.x * svec.x, obj.scale.y * svec.y, obj.scale.z * svec.z))

    bpy.context.view_layer.update()
    undo_ok = push_undo(f"Transform {obj.name}")
    return {
        "name": obj.name,
        "mode": mode,
        "space": space,
        "location": vec3_list(obj.location),
        "rotation_euler_deg": deg_list(obj.rotation_euler),
        "scale": vec3_list(obj.scale),
        "undo_available": undo_ok,
    }


def op_organize_collections(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    moves = args.get("moves")
    create_missing = bool(args.get("create_missing", True))
    if not isinstance(moves, dict) or not moves or len(moves) > 200:
        raise BridgeProtocolError("VALIDATION_ERROR", "Provide 1 to 200 object-to-collection moves.")

    plan = []
    missing_cols = set()
    for obj_name, target_col in moves.items():
        obj = get_object(obj_name)
        if not isinstance(target_col, str) or not target_col.strip():
            raise BridgeProtocolError("VALIDATION_ERROR", f"Invalid collection name for '{obj_name}'.")
        if bpy.data.collections.get(target_col) is None:
            if not create_missing:
                raise BridgeProtocolError("VALIDATION_ERROR", f"Collection '{target_col}' does not exist.")
            missing_cols.add(target_col)
        plan.append(
            {
                "object": obj.name,
                "from_collections": [c.name for c in obj.users_collection],
                "to_collection": target_col,
            }
        )

    confirm_token = args.get("confirm_token")
    if not confirm_token:
        token_info = confirmation_manager.issue(
            operation="organize_collections",
            args=args,
            session_id=get_session_id(),
        )
        return {
            "requires_confirmation": True,
            "dry_run": {
                "move_count": len(plan),
                "collections_to_create": sorted(missing_cols),
                "plan": plan,
            },
            **token_info,
        }

    confirmation_manager.consume(
        token=confirm_token,
        operation="organize_collections",
        args=args,
        session_id=get_session_id(),
    )

    for col_name in sorted(missing_cols):
        get_or_create_collection(col_name)

    moved = []
    for item in plan:
        obj = get_object(item["object"])
        actual = link_object_to_collection(obj, item["to_collection"])
        moved.append({"object": obj.name, "collection": actual})

    undo_ok = push_undo(f"Organize {len(moved)} objects into collections")
    return {"moved": moved, "undo_available": undo_ok}


def op_delete_objects(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    names = args.get("names")
    if not isinstance(names, list) or not names or len(names) > 100:
        raise BridgeProtocolError("VALIDATION_ERROR", "Provide a non-empty list of 1 to 100 object names.")

    targets = [get_object(n) for n in names]
    preview = [
        {"name": obj.name, "type": obj.type, "collections": [c.name for c in obj.users_collection]}
        for obj in targets
    ]

    confirm_token = args.get("confirm_token")
    if not confirm_token:
        token_info = confirmation_manager.issue(
            operation="delete_objects",
            args=args,
            session_id=get_session_id(),
        )
        return {
            "requires_confirmation": True,
            "dry_run": {"delete_count": len(preview), "objects": preview},
            **token_info,
        }

    confirmation_manager.consume(
        token=confirm_token,
        operation="delete_objects",
        args=args,
        session_id=get_session_id(),
    )

    deleted = []
    for obj in targets:
        deleted.append(obj.name)
        bpy.data.objects.remove(obj, do_unlink=True)

    undo_ok = push_undo(f"Delete {len(deleted)} objects")
    return {"deleted": deleted, "count": len(deleted), "undo_available": undo_ok}

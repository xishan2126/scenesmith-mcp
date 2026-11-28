"""Typed UV unwrapping, island packing, and UV quality audit operations."""

from __future__ import annotations

import math
from collections import deque
from typing import Any

import bmesh
import bpy

from ..bridge.protocol import BridgeProtocolError
from ._helpers import check_not_busy, ensure_object_mode, get_object, push_undo

SUPPORTED_UNWRAP_MODES = {"ANGLE_BASED", "CONFORMAL", "SMART_PROJECT", "CUBE_PROJECT"}


def _ensure_uv_layer(mesh: bpy.types.Mesh, uv_layer_name: str | None) -> str:
    if uv_layer_name:
        layer = mesh.uv_layers.get(uv_layer_name)
        if layer is None:
            layer = mesh.uv_layers.new(name=uv_layer_name)
        mesh.uv_layers.active = layer
        return layer.name
    if mesh.uv_layers.active is None:
        layer = mesh.uv_layers.new(name="UVMap")
        mesh.uv_layers.active = layer
        return layer.name
    return mesh.uv_layers.active.name


def op_unwrap_uvs(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()
    obj = get_object(args.get("object_name", ""), expected_type="MESH")
    mode = str(args.get("mode", "SMART_PROJECT")).upper()
    if mode not in SUPPORTED_UNWRAP_MODES:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported unwrap mode '{mode}'. Allowed: {sorted(SUPPORTED_UNWRAP_MODES)}.",
        )
    island_margin = float(args.get("island_margin", 0.02))
    angle_limit_deg = float(args.get("angle_limit_deg", 66.0))
    if not (0.0 <= island_margin <= 0.25):
        raise BridgeProtocolError("VALIDATION_ERROR", "island_margin must be between 0.0 and 0.25.")
    if not (1.0 <= angle_limit_deg <= 89.0):
        raise BridgeProtocolError("VALIDATION_ERROR", "angle_limit_deg must be between 1.0 and 89.0.")

    uv_name = _ensure_uv_layer(obj.data, args.get("uv_layer"))

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.mode_set(mode="EDIT")
        try:
            bpy.ops.mesh.select_all(action="SELECT")
            if mode == "SMART_PROJECT":
                bpy.ops.uv.smart_project(
                    angle_limit=math.radians(angle_limit_deg),
                    island_margin=island_margin,
                )
            elif mode == "CUBE_PROJECT":
                cube_size = float(args.get("cube_size", 1.0))
                bpy.ops.uv.cube_project(cube_size=max(0.01, min(100.0, cube_size)))
            else:
                bpy.ops.uv.unwrap(method=mode, margin=island_margin)
        finally:
            bpy.ops.object.mode_set(mode="OBJECT")

    undo_ok = push_undo(f"Unwrap UVs ({mode}) on {obj.name}")
    return {
        "object_name": obj.name,
        "uv_layer": uv_name,
        "mode": mode,
        "island_margin": island_margin,
        "undo_available": undo_ok,
    }


def op_pack_uvs(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()
    obj = get_object(args.get("object_name", ""), expected_type="MESH")
    if not obj.data.uv_layers:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Object '{obj.name}' has no UV layers to pack.")

    margin = float(args.get("margin", 0.02))
    rotate = bool(args.get("rotate", True))
    if not (0.0 <= margin <= 0.25):
        raise BridgeProtocolError("VALIDATION_ERROR", "margin must be between 0.0 and 0.25.")

    uv_name = _ensure_uv_layer(obj.data, args.get("uv_layer"))

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.mode_set(mode="EDIT")
        try:
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.select_all(action="SELECT")
            bpy.ops.uv.pack_islands(margin=margin, rotate=rotate)
        finally:
            bpy.ops.object.mode_set(mode="OBJECT")

    undo_ok = push_undo(f"Pack UVs on {obj.name}")
    return {
        "object_name": obj.name,
        "uv_layer": uv_name,
        "margin": margin,
        "rotate": rotate,
        "undo_available": undo_ok,
    }


def _poly_uv_area(uvs: list[tuple[float, float]]) -> float:
    if len(uvs) < 3:
        return 0.0
    area = 0.0
    for i in range(len(uvs)):
        x1, y1 = uvs[i]
        x2, y2 = uvs[(i + 1) % len(uvs)]
        area += x1 * y2 - x2 * y1
    return abs(area) * 0.5


def op_audit_uvs(args: dict[str, Any]) -> dict[str, Any]:
    obj = get_object(args.get("object_name", ""), expected_type="MESH")
    mesh = obj.data
    if not mesh.uv_layers:
        return {
            "object_name": obj.name,
            "has_uvs": False,
            "uv_layers": [],
            "issues": ["Mesh has no UV layers."],
        }

    layer_name = args.get("uv_layer")
    if layer_name:
        if layer_name not in mesh.uv_layers:
            raise BridgeProtocolError("VALIDATION_ERROR", f"UV layer '{layer_name}' not found on '{obj.name}'.")
        target_name = layer_name
    else:
        target_name = mesh.uv_layers.active.name if mesh.uv_layers.active else mesh.uv_layers[0].name

    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.get(target_name)
    if uv_layer is None:
        bm.free()
        return {"object_name": obj.name, "has_uvs": False, "uv_layers": [u.name for u in mesh.uv_layers]}

    out_of_bounds_loops = 0
    zero_uv_faces = 0
    ratios: list[float] = []
    face_bboxes: list[tuple[float, float, float, float]] = []
    min_u = min_v = float("inf")
    max_u = max_v = float("-inf")
    total_uv_area = 0.0

    # Group faces into UV islands via shared UV coordinates on shared edges
    face_island: dict[int, int] = {}
    bm.faces.ensure_lookup_table()
    for idx, f in enumerate(bm.faces):
        f.index = idx

    island_id = 0
    for f in bm.faces:
        if f.index in face_island:
            continue
        q = deque([f])
        face_island[f.index] = island_id
        while q:
            cur = q.popleft()
            for loop in cur.loops:
                uv_a = (round(loop[uv_layer].uv.x, 5), round(loop[uv_layer].uv.y, 5))
                for other_f in loop.vert.link_faces:
                    if other_f.index in face_island:
                        continue
                    for ol in other_f.loops:
                        if ol.vert == loop.vert:
                            uv_b = (round(ol[uv_layer].uv.x, 5), round(ol[uv_layer].uv.y, 5))
                            if uv_a == uv_b:
                                face_island[other_f.index] = island_id
                                q.append(other_f)
                                break
        island_id += 1

    island_boxes: dict[int, list[float]] = {}
    for f in bm.faces:
        coords = []
        f_min_u = f_min_v = float("inf")
        f_max_u = f_max_v = float("-inf")
        for loop in f.loops:
            u, v = float(loop[uv_layer].uv.x), float(loop[uv_layer].uv.y)
            coords.append((u, v))
            min_u, min_v = min(min_u, u), min(min_v, v)
            max_u, max_v = max(max_u, u), max(max_v, v)
            f_min_u, f_min_v = min(f_min_u, u), min(f_min_v, v)
            f_max_u, f_max_v = max(f_max_u, u), max(f_max_v, v)
            if u < -1e-4 or u > 1.0 + 1e-4 or v < -1e-4 or v > 1.0 + 1e-4:
                out_of_bounds_loops += 1

        uv_area = _poly_uv_area(coords)
        total_uv_area += uv_area
        if uv_area < 1e-9:
            zero_uv_faces += 1
        elif f.calc_area() > 1e-8:
            ratios.append(math.sqrt(uv_area / f.calc_area()))

        iid = face_island.get(f.index, 0)
        if iid not in island_boxes:
            island_boxes[iid] = [f_min_u, f_min_v, f_max_u, f_max_v]
        else:
            b = island_boxes[iid]
            b[0], b[1] = min(b[0], f_min_u), min(b[1], f_min_v)
            b[2], b[3] = max(b[2], f_max_u), max(b[3], f_max_v)
        face_bboxes.append((f_min_u, f_min_v, f_max_u, f_max_v))

    # Bounding-box overlap heuristic across distinct UV islands
    overlapping_island_pairs = 0
    boxes = list(island_boxes.values())
    for i in range(len(boxes)):
        ax0, ay0, ax1, ay1 = boxes[i]
        for j in range(i + 1, len(boxes)):
            bx0, by0, bx1, by1 = boxes[j]
            if ax0 < bx1 - 1e-5 and ax1 > bx0 + 1e-5 and ay0 < by1 - 1e-5 and ay1 > by0 + 1e-5:
                overlapping_island_pairs += 1

    density_ratio = (max(ratios) / min(ratios)) if ratios and min(ratios) > 1e-9 else 0.0
    bm.free()

    return {
        "object_name": obj.name,
        "has_uvs": True,
        "uv_layers": [u.name for u in mesh.uv_layers],
        "audited_layer": target_name,
        "island_count": island_id,
        "uv_bounds": {
            "min": [round(min_u, 5), round(min_v, 5)] if min_u != float("inf") else [0.0, 0.0],
            "max": [round(max_u, 5), round(max_v, 5)] if max_u != float("-inf") else [0.0, 0.0],
        },
        "total_uv_area": round(total_uv_area, 5),
        "out_of_unit_tile_loops": out_of_bounds_loops,
        "zero_area_uv_faces": zero_uv_faces,
        "overlapping_island_bbox_pairs": overlapping_island_pairs,
        "texel_density_max_min_ratio": round(density_ratio, 3),
    }

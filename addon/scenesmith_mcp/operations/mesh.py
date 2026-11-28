"""Mesh topology audit, normal recalculation, and merge-by-distance operations."""

from __future__ import annotations

from collections import deque
from typing import Any

import bmesh

from ..bridge.protocol import BridgeProtocolError
from ..bridge.timer import get_session_id
from ._helpers import check_not_busy, ensure_object_mode, get_object, push_undo
from .confirmation import confirmation_manager


def _count_islands(bm: bmesh.types.BMesh) -> int:
    visited: set[int] = set()
    islands = 0
    for v in bm.verts:
        if v.index in visited:
            continue
        islands += 1
        q = deque([v])
        visited.add(v.index)
        while q:
            cur = q.popleft()
            for e in cur.link_edges:
                other = e.other_vert(cur)
                if other.index not in visited:
                    visited.add(other.index)
                    q.append(other)
    return islands


def op_audit_mesh(args: dict[str, Any]) -> dict[str, Any]:
    obj = get_object(args.get("object_name", ""), expected_type="MESH")
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.verts.index_update()

    non_manifold_edges = sum(1 for e in bm.edges if not e.is_manifold)
    boundary_edges = sum(1 for e in bm.edges if e.is_boundary)
    loose_verts = sum(1 for v in bm.verts if not v.link_edges)
    loose_edges = sum(1 for e in bm.edges if not e.link_faces)
    degenerate_faces = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
    tris = sum(1 for f in bm.faces if len(f.verts) == 3)
    quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    islands = _count_islands(bm) if bm.verts else 0

    result = {
        "object_name": obj.name,
        "vertices": len(bm.verts),
        "edges": len(bm.edges),
        "faces": len(bm.faces),
        "tris": tris,
        "quads": quads,
        "ngons": ngons,
        "non_manifold_edges": non_manifold_edges,
        "boundary_edges": boundary_edges,
        "loose_vertices": loose_verts,
        "loose_edges": loose_edges,
        "degenerate_faces": degenerate_faces,
        "disconnected_islands": islands,
        "watertight": non_manifold_edges == 0 and boundary_edges == 0 and len(bm.faces) > 0,
    }
    bm.free()
    return result


def op_recalculate_normals(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()
    obj = get_object(args.get("object_name", ""), expected_type="MESH")
    inside = bool(args.get("inside", False))

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if bm.faces:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if inside:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
    face_count = len(bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

    undo_ok = push_undo(f"Recalculate normals on {obj.name}")
    return {
        "object_name": obj.name,
        "direction": "inside" if inside else "outside",
        "faces_processed": face_count,
        "undo_available": undo_ok,
    }


def op_merge_vertices(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()
    obj = get_object(args.get("object_name", ""), expected_type="MESH")
    distance = float(args.get("distance", 0.0001))
    if not (0.0 <= distance <= 1.0):
        raise BridgeProtocolError("VALIDATION_ERROR", "Merge distance must be between 0.0 and 1.0 meters.")

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    before_verts = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=distance)
    after_verts = len(bm.verts)
    merged_count = before_verts - after_verts

    confirm_token = args.get("confirm_token")
    if not confirm_token:
        bm.free()
        token_info = confirmation_manager.issue(
            operation="merge_vertices",
            args=args,
            session_id=get_session_id(),
        )
        return {
            "requires_confirmation": True,
            "dry_run": {
                "object_name": obj.name,
                "distance": distance,
                "before_vertices": before_verts,
                "after_vertices": after_verts,
                "vertices_to_merge": merged_count,
            },
            **token_info,
        }

    try:
        confirmation_manager.consume(
            token=confirm_token,
            operation="merge_vertices",
            args=args,
            session_id=get_session_id(),
        )
        bm.to_mesh(obj.data)
        obj.data.update()
    finally:
        bm.free()

    undo_ok = push_undo(f"Merge vertices on {obj.name}")
    return {
        "object_name": obj.name,
        "distance": distance,
        "before_vertices": before_verts,
        "after_vertices": after_verts,
        "merged_vertices": merged_count,
        "undo_available": undo_ok,
    }

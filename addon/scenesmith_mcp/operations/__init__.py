"""Allowlisted operation dispatcher and category permission enforcement."""

from __future__ import annotations

import importlib.util
from collections.abc import Callable
from typing import Any

from ..bridge.protocol import BridgeProtocolError

OperationFn = Callable[[dict[str, Any]], dict[str, Any]]

if importlib.util.find_spec("bpy") is not None:
    from . import (
        animation,
        camera_lighting,
        export,
        materials,
        mesh,
        modifiers,
        nodes,
        objects,
        rendering,
        scene,
        uv,
    )

    OPERATION_HANDLERS: dict[str, OperationFn] = {
        # Connection & scene inspection
        "ping": scene.op_ping,
        "get_capabilities": scene.op_get_capabilities,
        "get_scene_summary": scene.op_get_scene_summary,
        "list_objects": scene.op_list_objects,
        "inspect_object": scene.op_inspect_object,
        "inspect_collections": scene.op_inspect_collections,
        "get_project_dependencies": scene.op_get_project_dependencies,
        "validate_scene": scene.op_validate_scene,
        "save_checkpoint": scene.op_save_checkpoint,
        # Scene & object operations
        "create_primitive": objects.op_create_primitive,
        "duplicate_object": objects.op_duplicate_object,
        "rename_objects": objects.op_rename_objects,
        "transform_object": objects.op_transform_object,
        "organize_collections": objects.op_organize_collections,
        "delete_objects": objects.op_delete_objects,
        # Modifiers
        "add_modifier": modifiers.op_add_modifier,
        "configure_modifier": modifiers.op_configure_modifier,
        "apply_modifier": modifiers.op_apply_modifier,
        # Mesh & UV
        "audit_mesh": mesh.op_audit_mesh,
        "recalculate_normals": mesh.op_recalculate_normals,
        "merge_vertices": mesh.op_merge_vertices,
        "unwrap_uvs": uv.op_unwrap_uvs,
        "pack_uvs": uv.op_pack_uvs,
        "audit_uvs": uv.op_audit_uvs,
        # Materials & Nodes
        "create_material": materials.op_create_material,
        "assign_material": materials.op_assign_material,
        "configure_principled": materials.op_configure_principled,
        "connect_texture": materials.op_connect_texture,
        "inspect_node_tree": nodes.op_inspect_node_tree,
        "create_node_group": nodes.op_create_node_group,
        # Camera, lighting, render, animation & export
        "create_camera": camera_lighting.op_create_camera,
        "create_light": camera_lighting.op_create_light,
        "set_active_camera": camera_lighting.op_set_active_camera,
        "configure_render": rendering.op_configure_render,
        "render_scene": rendering.op_render_scene,
        "get_render_status": rendering.op_get_render_status,
        "set_keyframes": animation.op_set_keyframes,
        "set_frame_range": animation.op_set_frame_range,
        "export_asset": export.op_export_asset,
    }
else:
    OPERATION_HANDLERS: dict[str, OperationFn] = {}

CATEGORY_GATES: dict[str, str] = {
    "create_primitive": "allow_modeling",
    "duplicate_object": "allow_modeling",
    "transform_object": "allow_modeling",
    "add_modifier": "allow_modeling",
    "configure_modifier": "allow_modeling",
    "recalculate_normals": "allow_modeling",
    "unwrap_uvs": "allow_modeling",
    "pack_uvs": "allow_modeling",
    "create_material": "allow_modeling",
    "assign_material": "allow_modeling",
    "configure_principled": "allow_modeling",
    "connect_texture": "allow_modeling",
    "create_node_group": "allow_modeling",
    "create_camera": "allow_modeling",
    "create_light": "allow_modeling",
    "set_active_camera": "allow_modeling",
    "set_keyframes": "allow_modeling",
    "set_frame_range": "allow_modeling",
    "rename_objects": "allow_destructive",
    "organize_collections": "allow_destructive",
    "delete_objects": "allow_destructive",
    "apply_modifier": "allow_destructive",
    "merge_vertices": "allow_destructive",
    "configure_render": "allow_rendering",
    "render_scene": "allow_rendering",
    "export_asset": "allow_export",
    "save_checkpoint": "allow_export",
}


def _get_category_flags() -> dict[str, bool]:
    defaults = {
        "allow_modeling": True,
        "allow_rendering": True,
        "allow_export": True,
        "allow_destructive": True,
    }
    try:
        from ..preferences import _get_preferences

        prefs = _get_preferences()
        if prefs is None:
            return defaults
        return {key: bool(getattr(prefs, key, True)) for key in defaults}
    except Exception:
        return defaults


def dispatch_operation(operation: str, args: dict[str, Any]) -> dict[str, Any]:
    """Dispatch an allowlisted operation after checking capability gates."""
    handler = OPERATION_HANDLERS.get(operation)
    if handler is None:
        raise BridgeProtocolError(
            "UNKNOWN_OPERATION",
            f"Operation '{operation}' is not supported. Arbitrary code execution is disabled.",
        )

    gate_key = CATEGORY_GATES.get(operation)
    if gate_key is not None:
        flags = _get_category_flags()
        if not flags.get(gate_key, True):
            raise BridgeProtocolError(
                "CATEGORY_DISABLED",
                f"Operation '{operation}' is blocked because '{gate_key}' is disabled in SceneSmith preferences.",
                {"gate": gate_key},
            )

    return handler(args)

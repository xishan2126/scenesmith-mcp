"""Validated asset export operations (GLB, GLTF, FBX, STL, USD)."""

from __future__ import annotations

from typing import Any

import bpy

from ..bridge.protocol import BridgeProtocolError
from ..bridge.timer import get_session_id
from ._helpers import check_not_busy, ensure_object_mode, get_object
from .confirmation import confirmation_manager
from .paths import validate_local_path

FORMAT_EXTENSIONS = {
    "GLB": {".glb"},
    "GLTF": {".gltf"},
    "FBX": {".fbx"},
    "STL": {".stl"},
    "USD": {".usd", ".usda", ".usdc"},
}


def op_export_asset(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    ensure_object_mode()

    fmt = str(args.get("format", "GLB")).upper()
    if fmt not in FORMAT_EXTENSIONS:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported export format '{fmt}'. Allowed: {sorted(FORMAT_EXTENSIONS)}.",
        )

    out_path = validate_local_path(
        args.get("filepath", ""),
        allowed_extensions=FORMAT_EXTENSIONS[fmt],
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    object_names = args.get("object_names")
    selected_objs = []
    if object_names is not None:
        if not isinstance(object_names, list) or not object_names or len(object_names) > 200:
            raise BridgeProtocolError("VALIDATION_ERROR", "object_names must be a non-empty list of <= 200 names.")
        selected_objs = [get_object(n) for n in object_names]

    overwrite = bool(args.get("overwrite", False))
    preview_only = bool(args.get("preview_only", False))
    apply_modifiers = bool(args.get("apply_modifiers", True))
    global_scale = float(args.get("global_scale", 1.0))
    if not (0.001 <= global_scale <= 1000.0):
        raise BridgeProtocolError("VALIDATION_ERROR", "global_scale must be between 0.001 and 1000.0.")

    if out_path.exists() and not overwrite:
        raise BridgeProtocolError(
            "PATH_REJECTED",
            f"Export target '{out_path}' already exists. Pass overwrite=true to run dry-run confirmation.",
        )

    needs_confirm = preview_only or out_path.exists()
    confirm_token = args.get("confirm_token")
    if needs_confirm and not confirm_token:
        token_info = confirmation_manager.issue(
            operation="export_asset",
            args=args,
            session_id=get_session_id(),
        )
        return {
            "requires_confirmation": True,
            "dry_run": {
                "format": fmt,
                "filepath": str(out_path),
                "will_overwrite": out_path.exists(),
                "selection_only": bool(selected_objs),
                "objects": [o.name for o in selected_objs] if selected_objs else "ALL_SCENE_OBJECTS",
                "global_scale": global_scale,
                "apply_modifiers": apply_modifiers,
            },
            **token_info,
        }

    if confirm_token:
        confirmation_manager.consume(
            token=confirm_token,
            operation="export_asset",
            args=args,
            session_id=get_session_id(),
        )

    prev_selected = list(bpy.context.selected_objects)
    prev_active = bpy.context.view_layer.objects.active
    try:
        if selected_objs:
            for obj in bpy.data.objects:
                obj.select_set(False)
            for obj in selected_objs:
                obj.select_set(True)
            bpy.context.view_layer.objects.active = selected_objs[0]

        use_sel = bool(selected_objs)
        if fmt in {"GLB", "GLTF"}:
            if not hasattr(bpy.ops.export_scene, "gltf"):
                raise BridgeProtocolError("NOT_SUPPORTED", "glTF exporter is not enabled in this Blender build.")
            bpy.ops.export_scene.gltf(
                filepath=str(out_path),
                export_format="GLB" if fmt == "GLB" else "GLTF_SEPARATE",
                use_selection=use_sel,
                export_apply=apply_modifiers,
            )
        elif fmt == "FBX":
            if not hasattr(bpy.ops.export_scene, "fbx"):
                raise BridgeProtocolError("NOT_SUPPORTED", "FBX exporter is not enabled in this Blender build.")
            bpy.ops.export_scene.fbx(
                filepath=str(out_path),
                use_selection=use_sel,
                global_scale=global_scale,
                use_mesh_modifiers=apply_modifiers,
            )
        elif fmt == "STL":
            if hasattr(bpy.ops.wm, "stl_export"):
                bpy.ops.wm.stl_export(
                    filepath=str(out_path),
                    export_selected_objects=use_sel,
                    global_scale=global_scale,
                    apply_modifiers=apply_modifiers,
                )
            elif hasattr(bpy.ops.export_mesh, "stl"):
                bpy.ops.export_mesh.stl(
                    filepath=str(out_path),
                    use_selection=use_sel,
                    global_scale=global_scale,
                    use_mesh_modifiers=apply_modifiers,
                )
            else:
                raise BridgeProtocolError("NOT_SUPPORTED", "STL exporter is not available in this Blender build.")
        elif fmt == "USD":
            if not hasattr(bpy.ops.wm, "usd_export"):
                raise BridgeProtocolError("NOT_SUPPORTED", "USD exporter is not available in this Blender build.")
            bpy.ops.wm.usd_export(
                filepath=str(out_path),
                selected_objects_only=use_sel,
            )
    finally:
        for obj in bpy.data.objects:
            obj.select_set(obj in prev_selected)
        if prev_active is not None and prev_active.name in bpy.data.objects:
            bpy.context.view_layer.objects.active = prev_active

    if not out_path.is_file() or out_path.stat().st_size == 0:
        raise BridgeProtocolError("EXECUTION_ERROR", f"Export failed: '{out_path}' was not created or is empty.")

    return {
        "exported": True,
        "format": fmt,
        "filepath": str(out_path),
        "size_bytes": out_path.stat().st_size,
        "selection_only": bool(selected_objs),
        "objects": [o.name for o in selected_objs] if selected_objs else None,
    }

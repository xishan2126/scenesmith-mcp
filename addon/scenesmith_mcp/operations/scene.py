"""Scene inspection, dependency audit, validation, and checkpoint operations."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import bpy

from ..bridge.protocol import PROTOCOL_VERSION, BridgeProtocolError
from ..bridge.timer import ADDON_VERSION, get_bridge_status, get_session_id
from .confirmation import confirmation_manager
from .paths import next_versioned_path, validate_local_path


def op_ping(args: dict[str, Any]) -> dict[str, Any]:
    status = get_bridge_status()
    return {
        "ok": True,
        "addon": "SceneSmith MCP",
        "addon_version": ADDON_VERSION,
        "protocol_version": PROTOCOL_VERSION,
        "blender_version": status["blender_version"],
        "blender_version_tuple": list(bpy.app.version),
        "scene_name": bpy.context.scene.name if bpy.context.scene else None,
        "filepath": bpy.data.filepath or None,
    }


def op_get_capabilities(args: dict[str, Any]) -> dict[str, Any]:
    from . import CATEGORY_GATES, OPERATION_HANDLERS, _get_category_flags

    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    return {
        "protocol_version": PROTOCOL_VERSION,
        "addon_version": ADDON_VERSION,
        "blender_version": f"{bpy.app.version[0]}.{bpy.app.version[1]}.{bpy.app.version[2]}",
        "arbitrary_python_execution": False,
        "supported_operations": sorted(OPERATION_HANDLERS.keys()),
        "category_gates": _get_category_flags(),
        "operation_categories": CATEGORY_GATES,
        "available_render_engines": engines,
        "supported_export_formats": ["GLB", "GLTF", "FBX", "STL", "USD"],
        "unsupported_areas": [
            "arbitrary_python_exec_or_eval",
            "interactive_sculpt_brushes",
            "interactive_weight_painting",
            "heavy_physics_cache_baking",
            "remote_non_loopback_connections",
        ],
    }


def op_get_scene_summary(args: dict[str, Any]) -> dict[str, Any]:
    scene = bpy.context.scene
    type_counts = Counter(obj.type for obj in bpy.data.objects)
    warnings: list[str] = []

    if scene.camera is None:
        warnings.append("No active scene camera is set.")

    non_uniform = [
        obj.name
        for obj in bpy.data.objects
        if any(abs(obj.scale[i] - 1.0) > 1e-4 for i in range(3))
    ]
    if non_uniform:
        warnings.append(
            f"{len(non_uniform)} object(s) have unapplied non-unit scale (first 5: {non_uniform[:5]})."
        )

    missing_images = [img.name for img in bpy.data.images if img.source == "FILE" and not img.packed_file and not Path(bpy.path.abspath(img.filepath)).exists()]
    if missing_images:
        warnings.append(f"{len(missing_images)} external image(s) appear missing on disk.")

    unit_settings = scene.unit_settings
    return {
        "scene_name": scene.name,
        "filepath": bpy.data.filepath or None,
        "is_dirty": bool(bpy.data.is_dirty),
        "object_count": len(bpy.data.objects),
        "object_counts_by_type": dict(sorted(type_counts.items())),
        "collection_count": len(bpy.data.collections),
        "material_count": len(bpy.data.materials),
        "active_camera": scene.camera.name if scene.camera else None,
        "render_engine": scene.render.engine,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "resolution_percentage": scene.render.resolution_percentage,
        "frame_start": scene.frame_start,
        "frame_end": scene.frame_end,
        "frame_current": scene.frame_current,
        "fps": scene.render.fps,
        "units": {
            "system": unit_settings.system,
            "length_unit": unit_settings.length_unit,
            "scale_length": float(unit_settings.scale_length),
        },
        "warnings": warnings,
    }


def op_list_objects(args: dict[str, Any]) -> dict[str, Any]:
    type_filter = args.get("type_filter")
    collection_filter = args.get("collection")
    name_contains = args.get("name_contains")
    selected_only = bool(args.get("selected_only", False))
    offset = max(0, int(args.get("offset", 0)))
    limit = max(1, min(200, int(args.get("limit", 50))))

    selected_names = {obj.name for obj in bpy.context.selected_objects}
    active_name = bpy.context.view_layer.objects.active.name if bpy.context.view_layer.objects.active else None

    filtered = []
    for obj in sorted(bpy.data.objects, key=lambda o: o.name):
        if type_filter and obj.type != type_filter:
            continue
        if collection_filter and not any(c.name == collection_filter for c in obj.users_collection):
            continue
        if name_contains and name_contains.lower() not in obj.name.lower():
            continue
        if selected_only and obj.name not in selected_names:
            continue
        filtered.append(obj)

    total = len(filtered)
    page = filtered[offset : offset + limit]
    items = [
        {
            "name": obj.name,
            "type": obj.type,
            "location": [round(float(v), 4) for v in obj.location],
            "dimensions": [round(float(v), 4) for v in obj.dimensions],
            "collections": [c.name for c in obj.users_collection],
            "selected": obj.name in selected_names,
            "active": obj.name == active_name,
            "visible_viewport": not obj.hide_viewport,
            "visible_render": not obj.hide_render,
        }
        for obj in page
    ]
    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "items": items,
    }


def op_inspect_object(args: dict[str, Any]) -> dict[str, Any]:
    from ._helpers import deg_list, get_object, vec3_list

    obj = get_object(args.get("name", ""))
    data_info: dict[str, Any] = {
        "data_name": obj.data.name if obj.data else None,
        "data_users": obj.data.users if obj.data else 0,
    }
    if obj.type == "MESH" and obj.data is not None:
        mesh = obj.data
        data_info["mesh_stats"] = {
            "vertices": len(mesh.vertices),
            "edges": len(mesh.edges),
            "polygons": len(mesh.polygons),
            "uv_layers": [uv.name for uv in mesh.uv_layers],
            "active_uv": mesh.uv_layers.active.name if mesh.uv_layers.active else None,
        }
    elif obj.type == "CAMERA" and obj.data is not None:
        cam = obj.data
        data_info["camera"] = {
            "type": cam.type,
            "lens": float(cam.lens),
            "clip_start": float(cam.clip_start),
            "clip_end": float(cam.clip_end),
            "dof_enabled": bool(cam.dof.use_dof),
        }
    elif obj.type == "LIGHT" and obj.data is not None:
        light = obj.data
        data_info["light"] = {
            "light_type": light.type,
            "energy": float(light.energy),
            "color": [round(float(c), 4) for c in light.color],
        }

    return {
        "name": obj.name,
        "type": obj.type,
        "parent": obj.parent.name if obj.parent else None,
        "collections": [c.name for c in obj.users_collection],
        "location": vec3_list(obj.location),
        "rotation_euler_deg": deg_list(obj.rotation_euler),
        "scale": vec3_list(obj.scale),
        "dimensions": vec3_list(obj.dimensions),
        "hide_viewport": bool(obj.hide_viewport),
        "hide_render": bool(obj.hide_render),
        "modifiers": [{"name": m.name, "type": m.type, "show_viewport": m.show_viewport, "show_render": m.show_render} for m in obj.modifiers],
        "materials": [slot.material.name if slot.material else None for slot in obj.material_slots],
        **data_info,
    }


def _collection_tree(col: bpy.types.Collection) -> dict[str, Any]:
    return {
        "name": col.name,
        "hide_viewport": bool(col.hide_viewport),
        "hide_render": bool(col.hide_render),
        "objects": [o.name for o in col.objects],
        "children": [_collection_tree(c) for c in col.children],
    }


def op_inspect_collections(args: dict[str, Any]) -> dict[str, Any]:
    scene = bpy.context.scene
    return {
        "scene": scene.name,
        "root": _collection_tree(scene.collection),
        "total_collections": len(bpy.data.collections),
    }


def op_get_project_dependencies(args: dict[str, Any]) -> dict[str, Any]:
    images = []
    for img in bpy.data.images:
        if img.source != "FILE" and not img.filepath:
            continue
        abs_path = bpy.path.abspath(img.filepath) if img.filepath else ""
        exists = bool(img.packed_file) or (bool(abs_path) and Path(abs_path).exists())
        images.append(
            {
                "name": img.name,
                "filepath": img.filepath,
                "packed": bool(img.packed_file),
                "exists": exists,
                "colorspace": img.colorspace_settings.name,
            }
        )

    libraries = [
        {
            "name": lib.name,
            "filepath": lib.filepath,
            "exists": Path(bpy.path.abspath(lib.filepath)).exists() if lib.filepath else False,
        }
        for lib in bpy.data.libraries
    ]
    fonts = [
        {
            "name": f.name,
            "filepath": f.filepath,
            "packed": bool(f.packed_file),
        }
        for f in bpy.data.fonts
        if f.filepath and f.filepath != "<builtin>"
    ]
    return {
        "blend_filepath": bpy.data.filepath or None,
        "images": images,
        "libraries": libraries,
        "fonts": fonts,
    }


def op_validate_scene(args: dict[str, Any]) -> dict[str, Any]:
    profile = args.get("profile", "GENERAL")
    allowed_profiles = {"GENERAL", "GAME_EXPORT", "PRINT_3D", "RENDER_READY", "HANDOFF"}
    if profile not in allowed_profiles:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported validation profile '{profile}'. Allowed: {sorted(allowed_profiles)}.",
        )

    scene = bpy.context.scene
    findings: list[dict[str, Any]] = []

    def add(severity: str, code: str, message: str, targets: list[str] | None = None) -> None:
        findings.append(
            {
                "severity": severity,
                "code": code,
                "message": message,
                "targets": targets or [],
            }
        )

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not bpy.data.objects:
        add("warn", "EMPTY_SCENE", "Scene has no objects.")

    unapplied_scale = [o.name for o in meshes if any(abs(o.scale[i] - 1.0) > 1e-4 for i in range(3))]
    if unapplied_scale:
        add("warn", "UNAPPLIED_SCALE", "Mesh objects have non-unit scale.", unapplied_scale[:20])

    if profile in {"RENDER_READY", "GENERAL"} and scene.camera is None:
        severity = "fail" if profile == "RENDER_READY" else "warn"
        add(severity, "MISSING_ACTIVE_CAMERA", "No active camera is configured on the scene.")

    if profile == "RENDER_READY":
        lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
        if not lights and not (scene.world and scene.world.use_nodes):
            add("warn", "NO_LIGHTS", "Scene has no light objects.")
        if scene.render.resolution_x <= 0 or scene.render.resolution_y <= 0:
            add("fail", "INVALID_RESOLUTION", "Render resolution must be positive.")

    if profile == "GAME_EXPORT":
        no_uv = [o.name for o in meshes if not o.data.uv_layers]
        if no_uv:
            add("fail", "MISSING_UV_LAYER", "Mesh objects missing UV layers for game export.", no_uv[:20])
        no_mat = [o.name for o in meshes if len(o.material_slots) == 0]
        if no_mat:
            add("warn", "NO_MATERIAL_SLOT", "Mesh objects have no material slots.", no_mat[:20])

    if profile == "PRINT_3D":
        import bmesh

        non_manifold_objs = []
        for o in meshes:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            if any(not e.is_manifold for e in bm.edges):
                non_manifold_objs.append(o.name)
            bm.free()
        if non_manifold_objs:
            add("fail", "NON_MANIFOLD_MESH", "Mesh objects have non-manifold edges.", non_manifold_objs[:20])

    if profile == "HANDOFF":
        deps = op_get_project_dependencies({})
        missing_imgs = [i["name"] for i in deps["images"] if not i["exists"]]
        if missing_imgs:
            add("fail", "MISSING_TEXTURES", "External images are missing.", missing_imgs)

    if not findings:
        add("pass", "ALL_CHECKS_PASSED", f"Validation profile '{profile}' passed with no issues.")

    has_fail = any(f["severity"] == "fail" for f in findings)
    has_warn = any(f["severity"] == "warn" for f in findings)
    overall = "fail" if has_fail else ("warn" if has_warn else "pass")
    return {
        "profile": profile,
        "status": overall,
        "finding_count": len(findings),
        "findings": findings,
    }


def op_save_checkpoint(args: dict[str, Any]) -> dict[str, Any]:
    raw_path = args.get("filepath", "")
    overwrite = bool(args.get("overwrite", False))
    confirm_token = args.get("confirm_token")

    target = validate_local_path(raw_path, allowed_extensions={".blend"})
    target.parent.mkdir(parents=True, exist_ok=True)

    if overwrite and target.exists():
        if not confirm_token:
            token_info = confirmation_manager.issue(
                operation="save_checkpoint",
                args=args,
                session_id=get_session_id(),
            )
            return {
                "requires_confirmation": True,
                "dry_run": {
                    "action": "overwrite_blend_checkpoint",
                    "filepath": str(target),
                    "existing_size_bytes": target.stat().st_size,
                },
                **token_info,
            }
        confirmation_manager.consume(
            token=confirm_token,
            operation="save_checkpoint",
            args=args,
            session_id=get_session_id(),
        )
        final_path = target
    else:
        final_path = next_versioned_path(target) if not overwrite else target

    bpy.ops.wm.save_as_mainfile(filepath=str(final_path), copy=True)
    if not final_path.is_file():
        raise BridgeProtocolError("EXECUTION_ERROR", f"Checkpoint file was not written: '{final_path}'.")

    return {
        "saved": True,
        "filepath": str(final_path),
        "size_bytes": final_path.stat().st_size,
        "copy_mode": True,
    }

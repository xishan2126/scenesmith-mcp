"""Typed render configuration, approved still rendering, and status checks."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import bpy

from ..bridge.protocol import BridgeProtocolError
from ..bridge.timer import get_session_id
from ._helpers import check_not_busy, push_undo
from .confirmation import confirmation_manager
from .paths import validate_local_path

ALLOWED_IMAGE_FORMATS = {"PNG", "JPEG", "OPEN_EXR", "TIFF"}
_LAST_RENDER_STATUS: dict[str, Any] = {
    "has_rendered": False,
    "status": "IDLE",
    "output_path": None,
    "exists": False,
    "size_bytes": 0,
    "duration_seconds": None,
    "error": None,
}


def _resolve_engine(requested: str) -> str:
    available = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    req = requested.upper()
    if req in available:
        return req
    if req in {"EEVEE", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"}:
        for candidate in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            if candidate in available:
                return candidate
    if req == "CYCLES" and "CYCLES" in available:
        return "CYCLES"
    raise BridgeProtocolError(
        "NOT_SUPPORTED",
        f"Render engine '{requested}' is not available in this Blender build. Available: {sorted(available)}.",
    )


def op_configure_render(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    scene = bpy.context.scene
    render = scene.render

    if "engine" in args and args["engine"] is not None:
        render.engine = _resolve_engine(str(args["engine"]))

    if "resolution_x" in args and args["resolution_x"] is not None:
        rx = int(args["resolution_x"])
        if not (64 <= rx <= 8192):
            raise BridgeProtocolError("VALIDATION_ERROR", "resolution_x must be between 64 and 8192.")
        render.resolution_x = rx

    if "resolution_y" in args and args["resolution_y"] is not None:
        ry = int(args["resolution_y"])
        if not (64 <= ry <= 8192):
            raise BridgeProtocolError("VALIDATION_ERROR", "resolution_y must be between 64 and 8192.")
        render.resolution_y = ry

    if "resolution_percentage" in args and args["resolution_percentage"] is not None:
        pct = int(args["resolution_percentage"])
        if not (10 <= pct <= 200):
            raise BridgeProtocolError("VALIDATION_ERROR", "resolution_percentage must be between 10 and 200.")
        render.resolution_percentage = pct

    if "samples" in args and args["samples"] is not None:
        samples = int(args["samples"])
        if not (1 <= samples <= 4096):
            raise BridgeProtocolError("VALIDATION_ERROR", "samples must be between 1 and 4096.")
        if render.engine == "CYCLES" and hasattr(scene, "cycles"):
            scene.cycles.samples = samples
        elif hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = samples

    if "use_denoising" in args and args["use_denoising"] is not None:
        denoise = bool(args["use_denoising"])
        if render.engine == "CYCLES" and hasattr(scene, "cycles"):
            scene.cycles.use_denoising = denoise

    if "film_transparent" in args and args["film_transparent"] is not None:
        render.film_transparent = bool(args["film_transparent"])

    if "view_transform" in args and args["view_transform"] is not None:
        vt = str(args["view_transform"])
        available_vt = {
            v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items
        }
        if vt not in available_vt:
            raise BridgeProtocolError(
                "VALIDATION_ERROR",
                f"Unsupported view_transform '{vt}'. Available: {sorted(available_vt)}.",
            )
        scene.view_settings.view_transform = vt

    if "look" in args and args["look"] is not None:
        look = str(args["look"])
        available_looks = {
            v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items
        }
        if look not in available_looks:
            raise BridgeProtocolError(
                "VALIDATION_ERROR",
                f"Unsupported look '{look}'. Available: {sorted(available_looks)}.",
            )
        scene.view_settings.look = look

    if "exposure" in args and args["exposure"] is not None:
        exp = float(args["exposure"])
        if not (-10.0 <= exp <= 10.0):
            raise BridgeProtocolError("VALIDATION_ERROR", "exposure must be between -10.0 and 10.0.")
        scene.view_settings.exposure = exp

    if "file_format" in args and args["file_format"] is not None:
        fmt = str(args["file_format"]).upper()
        if fmt not in ALLOWED_IMAGE_FORMATS:
            raise BridgeProtocolError(
                "VALIDATION_ERROR",
                f"Unsupported file_format '{fmt}'. Allowed: {sorted(ALLOWED_IMAGE_FORMATS)}.",
            )
        render.image_settings.file_format = fmt

    if "color_mode" in args and args["color_mode"] is not None:
        cm = str(args["color_mode"]).upper()
        if cm not in {"BW", "RGB", "RGBA"}:
            raise BridgeProtocolError("VALIDATION_ERROR", "color_mode must be 'BW', 'RGB', or 'RGBA'.")
        render.image_settings.color_mode = cm

    if "output_path" in args and args["output_path"] is not None:
        validated = validate_local_path(str(args["output_path"]))
        render.filepath = str(validated)

    undo_ok = push_undo("Configure render settings")
    return {
        "engine": render.engine,
        "resolution": [render.resolution_x, render.resolution_y],
        "resolution_percentage": render.resolution_percentage,
        "film_transparent": bool(render.film_transparent),
        "view_transform": scene.view_settings.view_transform,
        "look": scene.view_settings.look,
        "exposure": float(scene.view_settings.exposure),
        "file_format": render.image_settings.file_format,
        "color_mode": render.image_settings.color_mode,
        "output_path": render.filepath,
        "undo_available": undo_ok,
    }


def op_render_scene(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    scene = bpy.context.scene
    if scene.camera is None:
        raise BridgeProtocolError("VALIDATION_ERROR", "Cannot render: no active camera is set on the scene.")

    raw_out = args.get("output_path") or scene.render.filepath
    out_path = validate_local_path(
        str(raw_out),
        allowed_extensions={".png", ".jpg", ".jpeg", ".exr", ".tif", ".tiff"},
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    eff_w = int(scene.render.resolution_x * scene.render.resolution_percentage / 100)
    eff_h = int(scene.render.resolution_y * scene.render.resolution_percentage / 100)
    samples = (
        scene.cycles.samples
        if scene.render.engine == "CYCLES" and hasattr(scene, "cycles")
        else getattr(getattr(scene, "eevee", None), "taa_render_samples", 16)
    )

    confirm_token = args.get("confirm_token")
    if not confirm_token:
        token_info = confirmation_manager.issue(
            operation="render_scene",
            args=args,
            session_id=get_session_id(),
        )
        return {
            "requires_confirmation": True,
            "dry_run": {
                "engine": scene.render.engine,
                "camera": scene.camera.name,
                "effective_resolution": [eff_w, eff_h],
                "samples": samples,
                "output_path": str(out_path),
                "will_overwrite_existing": out_path.exists(),
            },
            **token_info,
        }

    confirmation_manager.consume(
        token=confirm_token,
        operation="render_scene",
        args=args,
        session_id=get_session_id(),
    )

    scene.render.filepath = str(out_path)
    started = time.monotonic()
    _LAST_RENDER_STATUS.update(
        {
            "has_rendered": True,
            "status": "RUNNING",
            "output_path": str(out_path),
            "exists": False,
            "size_bytes": 0,
            "duration_seconds": None,
            "error": None,
        }
    )
    try:
        bpy.ops.render.render(write_still=True)
    except Exception as exc:
        _LAST_RENDER_STATUS["status"] = "ERROR"
        _LAST_RENDER_STATUS["error"] = f"{type(exc).__name__}: {exc}"
        raise BridgeProtocolError("EXECUTION_ERROR", f"Render failed: {exc}") from exc

    elapsed = round(time.monotonic() - started, 3)
    exists = out_path.is_file()
    size_bytes = out_path.stat().st_size if exists else 0
    _LAST_RENDER_STATUS.update(
        {
            "has_rendered": True,
            "status": "COMPLETED" if exists and size_bytes > 0 else "OUTPUT_MISSING",
            "output_path": str(out_path),
            "exists": exists,
            "size_bytes": size_bytes,
            "duration_seconds": elapsed,
            "error": None if exists and size_bytes > 0 else "Output image was not found after render.",
        }
    )
    if not exists or size_bytes == 0:
        raise BridgeProtocolError("EXECUTION_ERROR", f"Render completed but output file missing/empty: '{out_path}'.")

    return dict(_LAST_RENDER_STATUS)


def op_get_render_status(args: dict[str, Any]) -> dict[str, Any]:
    scene = bpy.context.scene
    status = dict(_LAST_RENDER_STATUS)
    if status["output_path"]:
        p = Path(status["output_path"])
        status["exists"] = p.is_file()
        status["size_bytes"] = p.stat().st_size if p.is_file() else 0
    status["active_settings"] = {
        "engine": scene.render.engine,
        "camera": scene.camera.name if scene.camera else None,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "resolution_percentage": scene.render.resolution_percentage,
        "filepath": scene.render.filepath,
    }
    return status

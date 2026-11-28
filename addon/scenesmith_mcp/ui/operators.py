"""Blender UI operators for bridge lifecycle, config copy, and scene audit."""

from __future__ import annotations

import json

import bpy

from ..bridge.timer import get_bridge_status, get_diagnostics, start_bridge, stop_bridge
from ..operations.scene import op_get_scene_summary, op_validate_scene


class SCENESMITH_OT_start_bridge(bpy.types.Operator):
    bl_idname = "scenesmith.start_bridge"
    bl_label = "Start SceneSmith Bridge"
    bl_description = "Start the loopback-only authenticated MCP bridge"

    def execute(self, context):
        root_pkg = __package__.rsplit(".", 1)[0] if __package__ and "." in __package__ else "scenesmith_mcp"
        prefs = context.preferences.addons.get(root_pkg)
        poll_interval = prefs.preferences.poll_interval if prefs else 0.02
        max_ops = prefs.preferences.max_ops_per_tick if prefs else 4
        try:
            status = start_bridge(poll_interval=poll_interval, max_ops_per_tick=max_ops)
            self.report({"INFO"}, f"SceneSmith bridge listening on {status['host']}:{status['port']}")
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, f"Failed to start bridge: {exc}")
            return {"CANCELLED"}


class SCENESMITH_OT_stop_bridge(bpy.types.Operator):
    bl_idname = "scenesmith.stop_bridge"
    bl_label = "Stop SceneSmith Bridge"
    bl_description = "Stop the local SceneSmith MCP bridge and clear session credentials"

    def execute(self, context):
        stop_bridge()
        self.report({"INFO"}, "SceneSmith bridge stopped.")
        return {"FINISHED"}


class SCENESMITH_OT_copy_mcp_config(bpy.types.Operator):
    bl_idname = "scenesmith.copy_mcp_config"
    bl_label = "Copy MCP Config"
    bl_description = "Copy a safe stdio MCP server configuration snippet to the clipboard (no secrets)"

    def execute(self, context):
        snippet = {
            "mcpServers": {
                "scenesmith": {
                    "command": "python",
                    "args": ["-m", "scenesmith_mcp.server"],
                }
            }
        }
        context.window_manager.clipboard = json.dumps(snippet, indent=2)
        self.report({"INFO"}, "Copied safe MCP stdio config snippet (without bridge secrets) to clipboard.")
        return {"FINISHED"}


class SCENESMITH_OT_scene_summary(bpy.types.Operator):
    bl_idname = "scenesmith.scene_summary"
    bl_label = "Scene Summary"
    bl_description = "Inspect current scene object counts, camera, and warnings"

    def execute(self, context):
        summary = op_get_scene_summary({})
        warn_count = len(summary["warnings"])
        self.report(
            {"INFO"},
            f"Scene '{summary['scene_name']}': {summary['object_count']} objects, "
            f"camera={summary['active_camera']}, warnings={warn_count}",
        )
        return {"FINISHED"}


class SCENESMITH_OT_run_audit(bpy.types.Operator):
    bl_idname = "scenesmith.run_audit"
    bl_label = "Run Scene Audit"
    bl_description = "Run SceneSmith GENERAL validation preflight on the active scene"

    def execute(self, context):
        report = op_validate_scene({"profile": "GENERAL"})
        level = {"pass": "INFO", "warn": "WARNING", "fail": "ERROR"}.get(report["status"], "INFO")
        self.report(
            {level},
            f"SceneSmith Audit [{report['status'].upper()}]: {report['finding_count']} finding(s).",
        )
        return {"FINISHED"}


class SCENESMITH_OT_diagnostics(bpy.types.Operator):
    bl_idname = "scenesmith.diagnostics"
    bl_label = "Copy Diagnostics"
    bl_description = "Copy redacted SceneSmith bridge diagnostics to the clipboard"

    def execute(self, context):
        diag = get_diagnostics()
        status = get_bridge_status()
        diag["blender_ui_status"] = status["status"]
        context.window_manager.clipboard = json.dumps(diag, indent=2)
        self.report({"INFO"}, "Copied redacted SceneSmith diagnostics to clipboard.")
        return {"FINISHED"}


CLASSES = (
    SCENESMITH_OT_start_bridge,
    SCENESMITH_OT_stop_bridge,
    SCENESMITH_OT_copy_mcp_config,
    SCENESMITH_OT_scene_summary,
    SCENESMITH_OT_run_audit,
    SCENESMITH_OT_diagnostics,
)

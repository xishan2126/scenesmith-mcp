"""3D View sidebar panel for SceneSmith MCP."""

from __future__ import annotations

import bpy

from ..bridge.timer import get_bridge_status, get_diagnostics


class SCENESMITH_PT_sidebar(bpy.types.Panel):
    bl_label = "SceneSmith MCP"
    bl_idname = "SCENESMITH_PT_sidebar"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SceneSmith"

    def draw(self, context) -> None:
        layout = self.layout
        status = get_bridge_status()
        diag = get_diagnostics()

        box = layout.box()
        icon = "LINKED" if status["running"] else "UNLINKED"
        box.label(text=f"Bridge: {status['status']}", icon=icon)
        if status["running"] and status["port"]:
            box.label(text=f"Loopback: {status['host']}:{status['port']}")
        else:
            box.label(text="Loopback: stopped")

        row = box.row(align=True)
        if status["running"]:
            row.operator("scenesmith.stop_bridge", text="Stop Bridge", icon="PAUSE")
        else:
            row.operator("scenesmith.start_bridge", text="Start Bridge", icon="PLAY")

        tools_box = layout.box()
        tools_box.label(text="Quick Checks", icon="VIEWZOOM")
        tools_box.operator("scenesmith.scene_summary", text="Scene Summary", icon="SCENE_DATA")
        tools_box.operator("scenesmith.run_audit", text="Run Scene Audit", icon="CHECKMARK")
        tools_box.operator("scenesmith.diagnostics", text="Copy Diagnostics", icon="COPYDOWN")

        if diag.get("last_request"):
            layout.label(text=f"Last op: {diag['last_request']}", icon="TIME")

        warn_box = layout.box()
        warn_box.label(text="Safety Notice", icon="ERROR")
        col = warn_box.column(align=True)
        col.scale_y = 0.85
        col.label(text="Connected AI agents can modify")
        col.label(text="this scene using enabled typed tools.")
        col.label(text="Arbitrary Python exec is disabled.")


CLASSES = (SCENESMITH_PT_sidebar,)

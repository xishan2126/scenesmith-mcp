"""Add-on preferences for SceneSmith MCP."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, FloatProperty, IntProperty

from .bridge.timer import get_bridge_status, get_diagnostics


def _get_preferences(context=None):
    ctx = context or bpy.context
    prefs = getattr(ctx, "preferences", None)
    if prefs is None:
        return None
    addon = prefs.addons.get(__package__)
    return addon.preferences if addon is not None else None


class SceneSmithPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    allow_modeling: BoolProperty(
        name="Allow Modeling & Scene Edits",
        description="Permit typed object, mesh, modifier, UV, material, and animation operations",
        default=True,
    )
    allow_export: BoolProperty(
        name="Allow File Exports & Checkpoints",
        description="Permit exporting GLTF/FBX/STL/USD and saving versioned .blend checkpoints",
        default=True,
    )
    allow_rendering: BoolProperty(
        name="Allow Render Configuration & Execution",
        description="Permit changing render settings and running approved still renders",
        default=True,
    )
    allow_destructive: BoolProperty(
        name="Allow Confirmed Destructive Operations",
        description="Permit confirmed deletions, modifier apply, vertex merge, and overwrites",
        default=True,
    )
    poll_interval: FloatProperty(
        name="Bridge Poll Interval (s)",
        description="Main-thread timer polling interval in seconds",
        default=0.02,
        min=0.005,
        max=0.25,
    )
    max_ops_per_tick: IntProperty(
        name="Max Ops Per Timer Tick",
        description="Maximum queued operations executed per main-thread timer tick",
        default=4,
        min=1,
        max=16,
    )

    def draw(self, context) -> None:
        layout = self.layout
        status = get_bridge_status()
        diag = get_diagnostics()

        box = layout.box()
        box.label(text="Bridge Status", icon="LINKED" if status["running"] else "UNLINKED")
        row = box.row(align=True)
        row.label(text=f"State: {status['status']}")
        endpoint = f"{status['host']}:{status['port']}" if status["port"] else "Not listening"
        row.label(text=f"Endpoint: {endpoint}")
        box.label(text=f"Protocol: v{status['protocol_version']} | Add-on: v{status['addon_version']}")
        box.label(text="Security: Loopback-only + per-session token (hidden from UI)")
        box.label(text="Safety Mode: Safe typed tools only (no arbitrary Python execution)")

        controls = box.row(align=True)
        controls.operator("scenesmith.start_bridge", text="Start Bridge", icon="PLAY")
        controls.operator("scenesmith.stop_bridge", text="Stop Bridge", icon="PAUSE")
        controls.operator("scenesmith.copy_mcp_config", text="Copy MCP Config", icon="COPYDOWN")
        controls.operator("scenesmith.diagnostics", text="Diagnostics", icon="INFO")

        if diag.get("last_error"):
            err_box = layout.box()
            err_box.label(text=f"Last Error: {diag['last_error']}", icon="ERROR")

        gate_box = layout.box()
        gate_box.label(text="Capability Gates", icon="LOCKED")
        gate_box.prop(self, "allow_modeling")
        gate_box.prop(self, "allow_rendering")
        gate_box.prop(self, "allow_export")
        gate_box.prop(self, "allow_destructive")

        perf_box = layout.box()
        perf_box.label(text="Main-Thread Timer Limits", icon="TIME")
        perf_box.prop(self, "poll_interval")
        perf_box.prop(self, "max_ops_per_tick")

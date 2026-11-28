"""SceneSmith MCP Blender Extension entry point.

Third-party Blender extension providing an authenticated loopback bridge and
allowlisted typed scene operations for MCP clients. Not affiliated with or
endorsed by Blender or the Blender Foundation.
"""

from __future__ import annotations

_REGISTERED_CLASSES: list[type] = []


def _on_load_pre(_dummy=None) -> None:
    try:
        from .operations.confirmation import confirmation_manager

        confirmation_manager.clear()
    except Exception:
        pass


def register() -> None:
    import bpy

    from .preferences import SceneSmithPreferences
    from .ui import CLASSES as UI_CLASSES

    classes = (SceneSmithPreferences, *UI_CLASSES)
    for cls in classes:
        if hasattr(bpy.types, cls.__name__):
            try:
                bpy.utils.unregister_class(cls)
            except Exception:
                pass
        bpy.utils.register_class(cls)
        _REGISTERED_CLASSES.append(cls)

    if _on_load_pre not in bpy.app.handlers.load_pre:
        bpy.app.handlers.load_pre.append(_on_load_pre)


def unregister() -> None:
    import bpy

    from .bridge.timer import stop_bridge

    stop_bridge()

    if _on_load_pre in bpy.app.handlers.load_pre:
        bpy.app.handlers.load_pre.remove(_on_load_pre)

    for cls in reversed(list(_REGISTERED_CLASSES)):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
    _REGISTERED_CLASSES.clear()

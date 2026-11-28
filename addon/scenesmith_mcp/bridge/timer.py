"""Main-thread bpy.app.timers lifecycle management for the SceneSmith bridge."""

from __future__ import annotations

import atexit
import time
from collections import deque
from typing import Any

from .auth import (
    generate_session_id,
    generate_session_token,
    remove_connection_descriptor,
    write_connection_descriptor,
)
from .listener import LoopbackBridgeServer
from .protocol import PROTOCOL_VERSION, redact_sensitive

ADDON_VERSION = "0.1.0"
DEFAULT_POLL_INTERVAL = 0.02


class _BridgeState:
    def __init__(self) -> None:
        self.status: str = "STOPPED"
        self.server: LoopbackBridgeServer | None = None
        self.session_id: str | None = None
        self.started_at: float | None = None
        self.last_error: str | None = None
        self.recent_errors: deque[str] = deque(maxlen=10)
        self.atexit_registered: bool = False
        self.poll_interval: float = DEFAULT_POLL_INTERVAL
        self.max_ops_per_tick: int = 4


_STATE = _BridgeState()


def _blender_version_string() -> str:
    try:
        import bpy  # type: ignore

        return f"{bpy.app.version[0]}.{bpy.app.version[1]}.{bpy.app.version[2]}"
    except Exception:
        return "0.0.0"


def _dispatch_operation(operation: str, args: dict[str, Any]) -> dict[str, Any]:
    from ..operations import dispatch_operation

    return dispatch_operation(operation, args)


def _record_error(message: str) -> None:
    safe_msg = redact_sensitive(message)
    _STATE.last_error = safe_msg
    _STATE.recent_errors.append(safe_msg)


def _timer_tick() -> float | None:
    """Main-thread timer callback polling the non-blocking loopback socket."""
    server = _STATE.server
    if server is None or not server.is_running:
        return None
    try:
        server.poll_once(
            _dispatch_operation,
            max_accepts_per_tick=4,
            max_ops_per_tick=_STATE.max_ops_per_tick,
            tick_budget_seconds=0.15,
        )
        if server.last_error:
            _record_error(server.last_error)
            server.last_error = None
    except Exception as exc:
        _record_error(f"Timer tick error: {type(exc).__name__}: {exc}")
    return _STATE.poll_interval


def _ensure_atexit() -> None:
    if not _STATE.atexit_registered:
        atexit.register(stop_bridge)
        _STATE.atexit_registered = True


def start_bridge(
    *,
    poll_interval: float = DEFAULT_POLL_INTERVAL,
    max_ops_per_tick: int = 4,
) -> dict[str, Any]:
    """Start the loopback bridge and register the main-thread timer."""
    if _STATE.server is not None and _STATE.server.is_running:
        return get_bridge_status()

    _STATE.status = "STARTING"
    _STATE.poll_interval = max(0.005, min(0.5, float(poll_interval)))
    _STATE.max_ops_per_tick = max(1, min(16, int(max_ops_per_tick)))

    token = generate_session_token()
    session_id = generate_session_id()
    server = LoopbackBridgeServer(host="127.0.0.1", port=0, token=token, session_id=session_id)

    try:
        port = server.start()
        write_connection_descriptor(
            host="127.0.0.1",
            port=port,
            token=token,
            session_id=session_id,
            blender_version=_blender_version_string(),
        )
    except Exception as exc:
        server.stop()
        remove_connection_descriptor()
        _STATE.status = "ERROR"
        _record_error(f"Failed to start bridge: {type(exc).__name__}: {exc}")
        raise

    _STATE.server = server
    _STATE.session_id = session_id
    _STATE.started_at = time.time()
    _STATE.status = "RUNNING"
    _STATE.last_error = None
    _ensure_atexit()

    try:
        import bpy  # type: ignore

        if not bpy.app.timers.is_registered(_timer_tick):
            bpy.app.timers.register(_timer_tick, first_interval=_STATE.poll_interval, persistent=True)
    except Exception:
        # Running outside Blender (e.g., pure-Python unit tests)
        pass

    return get_bridge_status()


def stop_bridge() -> dict[str, Any]:
    """Stop the bridge, unregister timers, and remove the connection descriptor."""
    try:
        import bpy  # type: ignore

        if bpy.app.timers.is_registered(_timer_tick):
            bpy.app.timers.unregister(_timer_tick)
    except Exception:
        pass

    if _STATE.server is not None:
        _STATE.server.stop()
        _STATE.server = None

    remove_connection_descriptor()

    try:
        from ..operations.confirmation import confirmation_manager

        confirmation_manager.clear()
    except Exception:
        pass

    _STATE.session_id = None
    _STATE.started_at = None
    _STATE.status = "STOPPED"
    return get_bridge_status()


def get_session_id() -> str:
    """Return the active bridge session ID, or 'no-session' when stopped."""
    return _STATE.session_id or "no-session"


def get_bridge_status() -> dict[str, Any]:
    """Return safe bridge status without exposing any secret token."""
    server = _STATE.server
    return {
        "status": _STATE.status,
        "running": bool(server is not None and server.is_running),
        "host": server.host if server is not None else "127.0.0.1",
        "port": server.bound_port if server is not None else None,
        "protocol_version": PROTOCOL_VERSION,
        "addon_version": ADDON_VERSION,
        "blender_version": _blender_version_string(),
        "session_id": _STATE.session_id,
        "started_at": _STATE.started_at,
    }


def get_diagnostics() -> dict[str, Any]:
    """Return redacted diagnostic details for UI and troubleshooting."""
    status = get_bridge_status()
    server = _STATE.server
    status["last_request"] = server.last_request_summary if server is not None else None
    status["queue"] = server.queue.stats() if server is not None else {"depth": 0, "max_depth": 32}
    status["last_error"] = _STATE.last_error
    status["recent_errors"] = list(_STATE.recent_errors)
    status["safety_mode"] = "safe_typed_tools_only"
    status["arbitrary_python_execution"] = False
    return status

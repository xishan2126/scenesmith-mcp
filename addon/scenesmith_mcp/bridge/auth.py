"""Per-session token generation, verification, and descriptor storage."""

from __future__ import annotations

import hmac
import json
import os
import secrets
import stat
import time
from pathlib import Path
from typing import Any

from .protocol import PROTOCOL_VERSION

DESCRIPTOR_FILENAME = "bridge_connection.json"


def generate_session_token() -> str:
    """Return a cryptographically random URL-safe bearer token."""
    return secrets.token_urlsafe(32)


def generate_session_id() -> str:
    """Return a random per-session identifier."""
    return secrets.token_hex(16)


def verify_token(provided: str, expected: str) -> bool:
    """Constant-time bearer token check."""
    if not provided or not expected:
        return False
    return hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8"))


def get_config_dir(create: bool = True) -> Path:
    """Resolve the local user directory for the bridge connection descriptor.

    Uses ``SCENESMITH_CONFIG_DIR`` if set (useful for isolated tests), otherwise
    ``bpy.utils.extension_path_user`` when inside Blender, or a user-local
    directory fallback.
    """
    override = os.environ.get("SCENESMITH_CONFIG_DIR")
    if override:
        path = Path(override).expanduser().resolve()
        if create:
            path.mkdir(parents=True, exist_ok=True)
        return path

    try:
        import bpy  # type: ignore

        pkg = __package__.rsplit(".", 1)[0] if __package__ and "." in __package__ else "scenesmith_mcp"
        ext_path = Path(bpy.utils.extension_path_user(pkg, create=create))
        return ext_path
    except Exception:
        base = Path.home() / ".config" / "scenesmith_mcp"
        if create:
            base.mkdir(parents=True, exist_ok=True)
        return base


def get_descriptor_path(config_dir: Path | None = None, create: bool = True) -> Path:
    """Return the path to ``bridge_connection.json``."""
    base = config_dir if config_dir is not None else get_config_dir(create=create)
    return base / DESCRIPTOR_FILENAME


def write_connection_descriptor(
    *,
    host: str,
    port: int,
    token: str,
    session_id: str,
    blender_version: str,
    config_dir: Path | None = None,
) -> Path:
    """Persist the local bridge connection descriptor with restrictive permissions."""
    path = get_descriptor_path(config_dir=config_dir, create=True)
    payload: dict[str, Any] = {
        "protocol_version": PROTOCOL_VERSION,
        "host": host,
        "port": port,
        "token": token,
        "session_id": session_id,
        "pid": os.getpid(),
        "started_at": time.time(),
        "blender_version": blender_version,
    }
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    try:
        os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass
    os.replace(tmp_path, path)
    try:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass
    return path


def read_connection_descriptor(config_dir: Path | None = None) -> dict[str, Any] | None:
    """Read the bridge connection descriptor if present and valid JSON."""
    path = get_descriptor_path(config_dir=config_dir, create=False)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def remove_connection_descriptor(config_dir: Path | None = None) -> None:
    """Remove the bridge connection descriptor on clean shutdown."""
    path = get_descriptor_path(config_dir=config_dir, create=False)
    try:
        if path.exists():
            path.unlink()
    except OSError:
        pass

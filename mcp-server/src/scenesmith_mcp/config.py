"""Configuration discovery, stderr logging, and secret redaction for SceneSmith MCP."""

from __future__ import annotations

import ipaddress
import json
import logging
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

DESCRIPTOR_FILENAME = "bridge_connection.json"
_TOKEN_RE = re.compile(r'("token"\s*:\s*")[^"]+(")', re.IGNORECASE)


class RedactingFilter(logging.Filter):
    """Ensure bearer tokens are never written to stderr logs."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = _TOKEN_RE.sub(r"\1<REDACTED>\2", record.msg)
        return True


def configure_stderr_logging(level: str = "INFO") -> logging.Logger:
    """Configure logging strictly on stderr so stdout remains clean for MCP stdio."""
    logger = logging.getLogger("scenesmith_mcp")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("[%(levelname)s] %(name)s: %(message)s"))
        handler.addFilter(RedactingFilter())
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.propagate = False
    return logger


@dataclass(slots=True)
class BridgeConnectionInfo:
    protocol_version: str
    host: str
    port: int
    token: str
    session_id: str
    blender_version: str
    source_path: Path


def _safe_glob(root: Path, patterns: tuple[str, ...]) -> list[Path]:
    found: list[Path] = []
    try:
        if not root.is_dir():
            return found
        for pattern in patterns:
            found.extend(root.glob(pattern))
    except OSError:
        return found
    return found


def _candidate_descriptor_paths() -> list[Path]:
    candidates: list[Path] = []
    override = os.environ.get("SCENESMITH_CONFIG_DIR")
    if override:
        candidates.append(Path(override).expanduser().resolve() / DESCRIPTOR_FILENAME)
        return candidates

    ext_env = os.environ.get("BLENDER_USER_EXTENSIONS")
    if ext_env:
        candidates.extend(
            _safe_glob(
                Path(ext_env).expanduser().resolve(),
                (
                    f".user/*/*scenesmith_mcp*/{DESCRIPTOR_FILENAME}",
                    f".user/*scenesmith_mcp*/{DESCRIPTOR_FILENAME}",
                ),
            )
        )

    # Standard fallback locations across Windows, macOS, and Linux
    candidates.append(Path.home() / ".config" / "scenesmith_mcp" / DESCRIPTOR_FILENAME)

    user_patterns = (
        f"*/extensions/.user/*/*scenesmith_mcp*/{DESCRIPTOR_FILENAME}",
        f"*/extensions/.user/*scenesmith_mcp*/{DESCRIPTOR_FILENAME}",
    )
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            candidates.extend(_safe_glob(Path(appdata) / "Blender Foundation" / "Blender", user_patterns))
    elif sys.platform == "darwin":
        candidates.extend(
            _safe_glob(Path.home() / "Library" / "Application Support" / "Blender", user_patterns)
        )
    else:
        xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "blender"
        candidates.extend(_safe_glob(xdg, user_patterns))

    return candidates


def is_loopback_host(host: str) -> bool:
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def discover_bridge_connection() -> BridgeConnectionInfo:
    """Locate and validate the active Blender bridge connection descriptor."""
    found: list[tuple[float, Path]] = []
    for path in _candidate_descriptor_paths():
        if path.is_file():
            try:
                found.append((path.stat().st_mtime, path))
            except OSError:
                continue

    if not found:
        raise RuntimeError(
            "SceneSmith Blender bridge is not running (no bridge_connection.json found). "
            "Open Blender -> 3D View -> Sidebar (N) -> SceneSmith -> Start Bridge."
        )

    found.sort(key=lambda item: item[0], reverse=True)
    descriptor_path = found[0][1]
    try:
        data = json.loads(descriptor_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Failed to read bridge descriptor '{descriptor_path}': {exc}") from exc

    host = str(data.get("host", ""))
    port = int(data.get("port", 0))
    token = str(data.get("token", ""))
    protocol_version = str(data.get("protocol_version", ""))
    session_id = str(data.get("session_id", ""))
    blender_version = str(data.get("blender_version", "unknown"))

    if not is_loopback_host(host) or not (1 <= port <= 65535) or not token:
        raise RuntimeError(
            f"Bridge descriptor '{descriptor_path}' is invalid or stale. Restart the SceneSmith bridge in Blender."
        )

    return BridgeConnectionInfo(
        protocol_version=protocol_version,
        host=host,
        port=port,
        token=token,
        session_id=session_id,
        blender_version=blender_version,
        source_path=descriptor_path,
    )

"""Local path validation, traversal blocking, and versioned checkpoint naming."""

from __future__ import annotations

import os
import re
from pathlib import Path

from ..bridge.protocol import BridgeProtocolError

_WINDOWS_RESERVED = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}
_VERSION_SUFFIX_RE = re.compile(r"^(?P<stem>.+?)_v(?P<num>\d{3,})$")


def validate_local_path(
    raw_path: str,
    *,
    must_exist: bool = False,
    allowed_extensions: set[str] | None = None,
    allow_relative: bool = False,
    base_dir: Path | None = None,
) -> Path:
    """Normalize and validate a user-specified local file path.

    Rejects empty strings, null bytes, UNC network shares, Windows device paths,
    reserved device filenames, and unapproved relative traversal.
    """
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise BridgeProtocolError("PATH_REJECTED", "Path must be a non-empty string.")

    cleaned = raw_path.strip()
    if "\x00" in cleaned:
        raise BridgeProtocolError("PATH_REJECTED", "Path contains null byte.")

    if cleaned.startswith("\\\\") or cleaned.startswith("//"):
        raise BridgeProtocolError(
            "PATH_REJECTED",
            "Network UNC shares and Windows device prefixes (\\\\... or //...) are rejected.",
        )

    raw_parts = re.split(r"[\\/]+", cleaned)
    if ".." in raw_parts:
        raise BridgeProtocolError("PATH_REJECTED", "Parent directory traversal ('..') is not allowed.")

    for part in raw_parts:
        stem = part.split(".")[0].upper()
        if stem in _WINDOWS_RESERVED:
            raise BridgeProtocolError("PATH_REJECTED", f"Reserved OS device name '{part}' is not allowed.")

    candidate = Path(cleaned)
    if not candidate.is_absolute():
        if not allow_relative:
            raise BridgeProtocolError(
                "PATH_REJECTED",
                "Path must be an explicit absolute local path.",
            )
        root = base_dir if base_dir is not None else Path.cwd()
        resolved = (root / candidate).resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError as exc:
            raise BridgeProtocolError("PATH_REJECTED", "Relative path escapes base directory.") from exc
    else:
        resolved = candidate.resolve()

    if allowed_extensions is not None:
        ext = resolved.suffix.lower()
        normalized_allowed = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in allowed_extensions}
        if ext not in normalized_allowed:
            raise BridgeProtocolError(
                "PATH_REJECTED",
                f"File extension '{ext}' is not allowed. Expected one of: {sorted(normalized_allowed)}.",
            )

    if must_exist and not resolved.is_file():
        raise BridgeProtocolError("PATH_REJECTED", f"Referenced file does not exist: '{resolved}'.")

    # Guard against writing inside sensitive system directories on Windows/POSIX
    lowered = str(resolved).lower()
    if os.name == "nt":
        win_dir = os.environ.get("WINDIR", r"C:\Windows").lower()
        if lowered.startswith(win_dir + "\\") or lowered == win_dir:
            raise BridgeProtocolError("PATH_REJECTED", "Writing into the Windows system directory is rejected.")

    return resolved


def next_versioned_path(target_path: Path) -> Path:
    """Return a non-clobbering versioned path (e.g. ``scene_v001.blend``)."""
    parent = target_path.parent
    suffix = target_path.suffix
    stem = target_path.stem

    match = _VERSION_SUFFIX_RE.match(stem)
    if match:
        base_stem = match.group("stem")
        counter = int(match.group("num"))
    else:
        base_stem = stem
        counter = 1

    if not target_path.exists() and match is None:
        candidate = parent / f"{base_stem}_v{counter:03d}{suffix}"
    else:
        candidate = target_path

    while candidate.exists():
        counter += 1
        candidate = parent / f"{base_stem}_v{counter:03d}{suffix}"
    return candidate

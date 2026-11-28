"""Build the SceneSmith MCP Blender extension archive using Blender's extension CLI."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = ROOT / "addon" / "scenesmith_mcp"
DIST_DIR = ROOT / "dist"


def find_blender_executable() -> str | None:
    env_bin = shutil.which("blender")
    if env_bin:
        return env_bin
    candidates = [
        Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None


def main() -> int:
    blender = find_blender_executable()
    if blender is None:
        print("Blender executable not found in PATH or standard install locations.", file=sys.stderr)
        return 1

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    out_zip = DIST_DIR / "scenesmith_mcp-0.1.0.zip"

    val_proc = subprocess.run(
        [blender, "--command", "extension", "validate", str(ADDON_DIR)],
        check=False,
        text=True,
    )
    if val_proc.returncode != 0:
        return val_proc.returncode

    build_proc = subprocess.run(
        [
            blender,
            "--command",
            "extension",
            "build",
            "--source-dir",
            str(ADDON_DIR),
            "--output-filepath",
            str(out_zip),
        ],
        check=False,
        text=True,
    )
    if build_proc.returncode != 0:
        return build_proc.returncode

    digest = hashlib.sha256(out_zip.read_bytes()).hexdigest()
    print(f"Built extension: {out_zip} ({out_zip.stat().st_size} bytes)")
    print(f"SHA-256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

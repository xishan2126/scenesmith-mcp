"""Pytest wrapper that runs the Blender background integration test suite when Blender is available."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
BLENDER_SCRIPT = ROOT / "tests" / "blender_background" / "run_blender_tests.py"


def _find_blender() -> str | None:
    found = shutil.which("blender")
    if found:
        return found
    for candidate in (
        Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"),
    ):
        if candidate.is_file():
            return str(candidate)
    return None


def test_blender_background_suite(tmp_path: Path) -> None:
    blender = _find_blender()
    if blender is None:
        pytest.skip("Blender executable not installed in this environment")

    env = dict(os.environ)
    user_dir = tmp_path / "blender_user"
    user_dir.mkdir(parents=True, exist_ok=True)
    env["BLENDER_USER_CONFIG"] = str(user_dir / "config")
    env["BLENDER_USER_DATAFILES"] = str(user_dir / "datafiles")
    env["BLENDER_USER_SCRIPTS"] = str(user_dir / "scripts")
    env["BLENDER_USER_EXTENSIONS"] = str(user_dir / "extensions")

    proc = subprocess.run(
        [
            blender,
            "--background",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "--python",
            str(BLENDER_SCRIPT),
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert proc.returncode == 0, f"Blender stderr:\n{proc.stderr}\nstdout:\n{proc.stdout}"
    assert "BLENDER_5_2_BACKGROUND_TESTS_PASSED" in proc.stdout

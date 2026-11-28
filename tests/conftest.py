"""Pytest configuration exposing the Blender addon package under `scenesmith_addon` without colliding with `scenesmith_mcp` server."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDON_PKG_DIR = ROOT / "addon" / "scenesmith_mcp"

if "scenesmith_addon" not in sys.modules:
    spec = importlib.util.spec_from_file_location(
        "scenesmith_addon",
        ADDON_PKG_DIR / "__init__.py",
        submodule_search_locations=[str(ADDON_PKG_DIR)],
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["scenesmith_addon"] = mod
    spec.loader.exec_module(mod)

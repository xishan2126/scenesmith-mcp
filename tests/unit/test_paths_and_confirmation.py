"""Unit tests for path safety validation and state-bound confirmation tokens."""

from __future__ import annotations

from pathlib import Path

import pytest
from scenesmith_addon.bridge.protocol import BridgeProtocolError  # type: ignore
from scenesmith_addon.operations.confirmation import ConfirmationManager  # type: ignore
from scenesmith_addon.operations.paths import next_versioned_path, validate_local_path  # type: ignore


def test_path_safety_rejections(tmp_path: Path) -> None:
    # Traversal
    with pytest.raises(BridgeProtocolError) as exc:
        validate_local_path(str(tmp_path / ".." / "escape.glb"))
    assert exc.value.code == "PATH_REJECTED"

    # UNC share
    with pytest.raises(BridgeProtocolError) as exc2:
        validate_local_path(r"\\fileserver\share\model.glb")
    assert exc2.value.code == "PATH_REJECTED"

    # Device name
    with pytest.raises(BridgeProtocolError) as exc3:
        validate_local_path(str(tmp_path / "CON.glb"))
    assert exc3.value.code == "PATH_REJECTED"

    # Null byte
    with pytest.raises(BridgeProtocolError) as exc4:
        validate_local_path(str(tmp_path / "model\x00.glb"))
    assert exc4.value.code == "PATH_REJECTED"

    # Disallowed extension
    with pytest.raises(BridgeProtocolError) as exc5:
        validate_local_path(str(tmp_path / "bad.exe"), allowed_extensions={".glb"})
    assert exc5.value.code == "PATH_REJECTED"

    # Valid path
    valid = validate_local_path(str(tmp_path / "asset.glb"), allowed_extensions={".glb"})
    assert valid == (tmp_path / "asset.glb").resolve()


def test_next_versioned_path_never_clobbers(tmp_path: Path) -> None:
    base = tmp_path / "scene.blend"
    v1 = next_versioned_path(base)
    assert v1.name == "scene_v001.blend"
    v1.write_text("x", encoding="utf-8")

    v2 = next_versioned_path(base)
    assert v2.name == "scene_v002.blend"
    v2.write_text("y", encoding="utf-8")

    v3 = next_versioned_path(v2)
    assert v3.name == "scene_v003.blend"


def test_confirmation_token_lifecycle() -> None:
    mgr = ConfirmationManager(ttl_seconds=60.0)
    args = {"names": ["Cube"]}
    issued = mgr.issue(
        operation="delete_objects",
        args=args,
        session_id="sess-1",
        scene_fingerprint="fp-1",
        now=100.0,
    )
    tok = issued["confirm_token"]

    # Wrong args rejected (token is consumed or invalidates)
    mgr2 = ConfirmationManager(ttl_seconds=60.0)
    tok2 = mgr2.issue(
        operation="delete_objects",
        args=args,
        session_id="sess-1",
        scene_fingerprint="fp-1",
        now=100.0,
    )["confirm_token"]
    with pytest.raises(BridgeProtocolError) as mismatch:
        mgr2.consume(
            token=tok2,
            operation="delete_objects",
            args={"names": ["Sphere"]},
            session_id="sess-1",
            scene_fingerprint="fp-1",
            now=105.0,
        )
    assert mismatch.value.code == "CONFIRMATION_INVALID"

    # Changed scene state rejected
    tok3 = mgr2.issue(
        operation="delete_objects",
        args=args,
        session_id="sess-1",
        scene_fingerprint="fp-1",
        now=100.0,
    )["confirm_token"]
    with pytest.raises(BridgeProtocolError) as changed:
        mgr2.consume(
            token=tok3,
            operation="delete_objects",
            args=args,
            session_id="sess-1",
            scene_fingerprint="fp-2",
            now=105.0,
        )
    assert changed.value.code == "SCENE_STATE_CHANGED"

    # Valid consume succeeds once, second reuse fails
    mgr.consume(
        token=tok,
        operation="delete_objects",
        args=args,
        session_id="sess-1",
        scene_fingerprint="fp-1",
        now=110.0,
    )
    with pytest.raises(BridgeProtocolError) as reused:
        mgr.consume(
            token=tok,
            operation="delete_objects",
            args=args,
            session_id="sess-1",
            scene_fingerprint="fp-1",
            now=111.0,
        )
    assert reused.value.code == "CONFIRMATION_INVALID"

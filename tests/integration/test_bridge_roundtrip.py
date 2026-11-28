"""Integration test between BlenderBridgeClient and LoopbackBridgeServer."""

from __future__ import annotations

import asyncio
import threading
import time
from pathlib import Path

import pytest
from scenesmith_addon.bridge import start_bridge, stop_bridge  # type: ignore
from scenesmith_addon.bridge.timer import _STATE  # type: ignore
from scenesmith_mcp.bridge_client import BlenderBridgeClient, BridgeClientError


def test_bridge_client_when_stopped(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SCENESMITH_CONFIG_DIR", str(tmp_path))
    client = BlenderBridgeClient(default_timeout=2.0)
    with pytest.raises(BridgeClientError) as exc:
        asyncio.run(client.call("ping"))
    assert exc.value.code == "BRIDGE_NOT_RUNNING"


def test_bridge_roundtrip_and_clean_stop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SCENESMITH_CONFIG_DIR", str(tmp_path))
    status = start_bridge()
    assert status["running"] is True
    assert status["host"] == "127.0.0.1"
    assert (tmp_path / "bridge_connection.json").is_file()

    stop_flag = threading.Event()

    def _poller() -> None:
        while not stop_flag.is_set():
            srv = _STATE.server
            if srv is not None:
                srv.poll_once(lambda op, args: {"echo_op": op, "args": args})
            time.sleep(0.01)

    t = threading.Thread(target=_poller, daemon=True)
    t.start()
    try:
        client = BlenderBridgeClient(default_timeout=3.0)
        res = asyncio.run(client.call("ping", {"hello": "world"}))
        assert res["echo_op"] == "ping"
        assert res["args"] == {"hello": "world"}
    finally:
        stop_flag.set()
        t.join(timeout=2.0)
        stop_bridge()

    assert not (tmp_path / "bridge_connection.json").exists()
    with pytest.raises(BridgeClientError):
        asyncio.run(BlenderBridgeClient(default_timeout=1.0).call("ping"))

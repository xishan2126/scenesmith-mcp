"""Real MCP stdio handshake, listing, and tool-call integration tests."""

from __future__ import annotations

import asyncio
import json
import os
import sys
import threading
import time
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from scenesmith_addon.bridge import start_bridge, stop_bridge  # type: ignore
from scenesmith_addon.bridge.timer import _STATE  # type: ignore

ROOT = Path(__file__).resolve().parent.parent.parent


def test_mcp_stdio_handshake_and_live_ping(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("SCENESMITH_CONFIG_DIR", str(tmp_path))

    async def _run_client() -> None:
        env = dict(os.environ)
        env["SCENESMITH_CONFIG_DIR"] = str(tmp_path)
        env["PYTHONPATH"] = str(ROOT / "mcp-server" / "src")
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "scenesmith_mcp.server"],
            env=env,
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                init = await session.initialize()
                assert init.server_info.name == "scenesmith-mcp"

                tools = await session.list_tools()
                assert len(tools.tools) == 39

                resources = await session.list_resources()
                assert len(resources.resources) == 5

                prompts = await session.list_prompts()
                assert len(prompts.prompts) == 4

                # 1. Calling ping when Blender bridge is stopped returns clean typed error JSON
                stopped_res = await session.call_tool("scenesmith.ping", {})
                stopped_payload = json.loads(stopped_res.content[0].text)
                assert stopped_payload["ok"] is False
                assert stopped_payload["error"]["code"] == "BRIDGE_NOT_RUNNING"

                # 2. Start bridge and verify live round-trip over MCP stdio -> TCP bridge
                start_bridge()
                stop_evt = threading.Event()

                def _poll() -> None:
                    while not stop_evt.is_set():
                        srv = _STATE.server
                        if srv is not None:
                            srv.poll_once(lambda op, args: {"ok": True, "op": op, "blender_version": "5.2.1"})
                        time.sleep(0.01)

                poller = threading.Thread(target=_poll, daemon=True)
                poller.start()
                try:
                    live_res = await session.call_tool("scenesmith.ping", {})
                    live_payload = json.loads(live_res.content[0].text)
                    assert live_payload["ok"] is True
                    assert live_payload["blender_version"] == "5.2.1"
                finally:
                    stop_evt.set()
                    poller.join(timeout=2.0)
                    stop_bridge()

    asyncio.run(_run_client())

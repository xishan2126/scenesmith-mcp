"""Authenticated loopback TCP client communicating with the Blender bridge."""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from typing import Any

from .config import BridgeConnectionInfo, configure_stderr_logging, discover_bridge_connection

PROTOCOL_VERSION = "1.0"
MAX_MESSAGE_BYTES = 1_048_576
DEFAULT_TIMEOUT_SECONDS = 15.0

logger = configure_stderr_logging()


class BridgeClientError(Exception):
    """Structured client-side or bridge-returned error."""

    def __init__(self, code: str, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        return {"ok": False, "error": {"code": self.code, "message": self.message, "details": self.details}}


class BlenderBridgeClient:
    """Async client that sends typed operations to Blender over loopback TCP."""

    def __init__(self, default_timeout: float = DEFAULT_TIMEOUT_SECONDS) -> None:
        self.default_timeout = default_timeout

    async def call(
        self,
        operation: str,
        args: dict[str, Any] | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Execute a typed operation on the active Blender bridge."""
        try:
            conn_info: BridgeConnectionInfo = discover_bridge_connection()
        except RuntimeError as exc:
            raise BridgeClientError("BRIDGE_NOT_RUNNING", str(exc)) from exc

        if conn_info.protocol_version != PROTOCOL_VERSION:
            raise BridgeClientError(
                "PROTOCOL_MISMATCH",
                f"Bridge protocol '{conn_info.protocol_version}' does not match server '{PROTOCOL_VERSION}'.",
            )

        request_id = f"req-{uuid.uuid4().hex}"
        envelope = {
            "protocol_version": PROTOCOL_VERSION,
            "request_id": request_id,
            "token": conn_info.token,
            "operation": operation,
            "args": args or {},
            "timestamp": time.time(),
        }
        payload = (json.dumps(envelope, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")
        if len(payload) > MAX_MESSAGE_BYTES:
            raise BridgeClientError("PAYLOAD_TOO_LARGE", "Request payload exceeds 1 MiB limit.")

        effective_timeout = timeout if timeout is not None else self.default_timeout
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(conn_info.host, conn_info.port, limit=MAX_MESSAGE_BYTES),
                timeout=min(5.0, effective_timeout),
            )
        except OSError as exc:
            raise BridgeClientError(
                "BRIDGE_UNREACHABLE",
                f"Could not connect to SceneSmith Blender bridge at {conn_info.host}:{conn_info.port}. "
                "Verify Blender is open and the bridge is running (descriptor may be stale).",
            ) from exc
        except TimeoutError as exc:
            raise BridgeClientError("BRIDGE_TIMEOUT", "Timed out connecting to the Blender bridge.") from exc

        try:
            writer.write(payload)
            await asyncio.wait_for(writer.drain(), timeout=5.0)
            raw_line = await asyncio.wait_for(reader.readline(), timeout=effective_timeout)
        except TimeoutError as exc:
            raise BridgeClientError(
                "REQUEST_TIMEOUT",
                f"Operation '{operation}' timed out after {effective_timeout:.1f}s waiting for Blender.",
            ) from exc
        except OSError as exc:
            raise BridgeClientError("BRIDGE_DISCONNECTED", f"Bridge connection dropped: {exc}") from exc
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass

        if not raw_line:
            raise BridgeClientError("BRIDGE_DISCONNECTED", "Bridge closed connection without sending a response.")

        try:
            resp = json.loads(raw_line.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise BridgeClientError("MALFORMED_RESPONSE", f"Invalid JSON response from bridge: {exc}") from exc

        if resp.get("request_id") and resp.get("request_id") != request_id:
            raise BridgeClientError("RESPONSE_MISMATCH", "Bridge returned mismatched request_id.")

        if not resp.get("ok"):
            err = resp.get("error") or {}
            raise BridgeClientError(
                str(err.get("code", "BRIDGE_ERROR")),
                str(err.get("message", "Unknown bridge error.")),
                err.get("details") if isinstance(err.get("details"), dict) else {},
            )

        result = resp.get("result")
        return result if isinstance(result, dict) else {"value": result}

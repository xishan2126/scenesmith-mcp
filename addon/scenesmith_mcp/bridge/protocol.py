"""Bridge protocol models, framing, validation, and log redaction."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from typing import Any

PROTOCOL_VERSION = "1.0"
MAX_MESSAGE_BYTES = 1_048_576  # 1 MiB
MAX_QUEUE_DEPTH = 32
MAX_CLIENTS = 4
REQUEST_TTL_SECONDS = 60.0

_TOKEN_RE = re.compile(r'("token"\s*:\s*")[^"]+(")', re.IGNORECASE)
_BEARER_RE = re.compile(r"(Bearer\s+)[A-Za-z0-9\-_~=+/]+", re.IGNORECASE)


class BridgeProtocolError(Exception):
    """Structured error raised during bridge framing, auth, or dispatch."""

    def __init__(
        self,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "details": self.details,
        }


@dataclass(slots=True)
class BridgeRequest:
    """Validated incoming bridge request."""

    protocol_version: str
    request_id: str
    token: str
    operation: str
    args: dict[str, Any]
    timestamp: float


@dataclass(slots=True)
class BridgeResponse:
    """Outgoing bridge response envelope."""

    protocol_version: str
    request_id: str
    ok: bool
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "protocol_version": self.protocol_version,
            "request_id": self.request_id,
            "ok": self.ok,
            "result": self.result,
            "error": self.error,
        }


def redact_sensitive(text: str) -> str:
    """Redact bearer tokens and JSON token fields from diagnostic strings."""
    redacted = _TOKEN_RE.sub(r"\1<REDACTED>\2", text)
    redacted = _BEARER_RE.sub(r"\1<REDACTED>", redacted)
    return redacted


def encode_message(payload: dict[str, Any]) -> bytes:
    """Serialize a dictionary to a bounded UTF-8 JSON line."""
    raw = (json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")
    if len(raw) > MAX_MESSAGE_BYTES:
        raise BridgeProtocolError(
            "PAYLOAD_TOO_LARGE",
            f"Encoded message exceeds {MAX_MESSAGE_BYTES} bytes.",
            {"size": len(raw), "limit": MAX_MESSAGE_BYTES},
        )
    return raw


def decode_request(raw_line: bytes, now: float | None = None) -> BridgeRequest:
    """Parse and validate a single newline-delimited JSON request frame."""
    if len(raw_line) > MAX_MESSAGE_BYTES:
        raise BridgeProtocolError(
            "PAYLOAD_TOO_LARGE",
            f"Request exceeds {MAX_MESSAGE_BYTES} bytes.",
            {"size": len(raw_line), "limit": MAX_MESSAGE_BYTES},
        )
    try:
        data = json.loads(raw_line.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BridgeProtocolError("MALFORMED_JSON", f"Invalid JSON payload: {exc}") from exc

    if not isinstance(data, dict):
        raise BridgeProtocolError("MALFORMED_JSON", "Request payload must be a JSON object.")

    version = data.get("protocol_version")
    if version != PROTOCOL_VERSION:
        raise BridgeProtocolError(
            "PROTOCOL_MISMATCH",
            f"Unsupported protocol version '{version}'. Expected '{PROTOCOL_VERSION}'.",
            {"expected": PROTOCOL_VERSION, "received": version},
        )

    request_id = data.get("request_id")
    if not isinstance(request_id, str) or not request_id or len(request_id) > 128:
        raise BridgeProtocolError("MALFORMED_JSON", "Field 'request_id' must be a non-empty string <= 128 chars.")

    token = data.get("token")
    if not isinstance(token, str) or not token:
        raise BridgeProtocolError("AUTH_FAILED", "Missing bridge authentication token.")

    operation = data.get("operation")
    if not isinstance(operation, str) or not operation or len(operation) > 64:
        raise BridgeProtocolError("UNKNOWN_OPERATION", "Field 'operation' must be a non-empty string.")

    args = data.get("args", {})
    if not isinstance(args, dict):
        raise BridgeProtocolError("VALIDATION_ERROR", "Field 'args' must be a JSON object.")

    ts = data.get("timestamp")
    if not isinstance(ts, (int, float)):
        raise BridgeProtocolError("MALFORMED_JSON", "Field 'timestamp' must be a numeric epoch timestamp.")

    current_time = time.time() if now is None else now
    if abs(current_time - float(ts)) > REQUEST_TTL_SECONDS:
        raise BridgeProtocolError(
            "REQUEST_EXPIRED",
            f"Request timestamp is outside the {REQUEST_TTL_SECONDS:.0f}s validity window.",
        )

    return BridgeRequest(
        protocol_version=version,
        request_id=request_id,
        token=token,
        operation=operation,
        args=args,
        timestamp=float(ts),
    )


def make_success_response(request_id: str, result: dict[str, Any]) -> BridgeResponse:
    """Build a standard success response envelope."""
    return BridgeResponse(
        protocol_version=PROTOCOL_VERSION,
        request_id=request_id,
        ok=True,
        result=result,
        error=None,
    )


def make_error_response(
    request_id: str,
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> BridgeResponse:
    """Build a standard error response envelope."""
    return BridgeResponse(
        protocol_version=PROTOCOL_VERSION,
        request_id=request_id,
        ok=False,
        result=None,
        error={"code": code, "message": redact_sensitive(message), "details": details or {}},
    )

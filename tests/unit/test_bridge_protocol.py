"""Unit tests for SceneSmith bridge protocol, auth, queue, and listener."""

from __future__ import annotations

import json
import socket
import time
from pathlib import Path

import pytest
from scenesmith_addon.bridge.auth import (  # type: ignore
    generate_session_id,
    generate_session_token,
    read_connection_descriptor,
    remove_connection_descriptor,
    verify_token,
    write_connection_descriptor,
)
from scenesmith_addon.bridge.listener import LoopbackBridgeServer, is_loopback_host  # type: ignore
from scenesmith_addon.bridge.protocol import (  # type: ignore
    MAX_MESSAGE_BYTES,
    PROTOCOL_VERSION,
    BridgeProtocolError,
    BridgeRequest,
    decode_request,
    encode_message,
    redact_sensitive,
)
from scenesmith_addon.bridge.request_queue import BoundedRequestQueue  # type: ignore


def test_loopback_host_validation() -> None:
    assert is_loopback_host("127.0.0.1")
    assert is_loopback_host("::1")
    assert is_loopback_host("localhost")
    assert not is_loopback_host("0.0.0.0")
    assert not is_loopback_host("192.168.1.10")
    assert not is_loopback_host("example.com")

    with pytest.raises(ValueError):
        LoopbackBridgeServer(host="0.0.0.0", port=0, token="abc", session_id="s1")


def test_token_generation_and_verification(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SCENESMITH_CONFIG_DIR", str(tmp_path))
    tok = generate_session_token()
    sid = generate_session_id()
    assert len(tok) >= 32
    assert verify_token(tok, tok)
    assert not verify_token("wrong", tok)
    assert not verify_token("", tok)

    desc_path = write_connection_descriptor(
        host="127.0.0.1",
        port=50123,
        token=tok,
        session_id=sid,
        blender_version="5.2.1",
    )
    assert desc_path.is_file()
    loaded = read_connection_descriptor()
    assert loaded is not None
    assert loaded["token"] == tok
    assert loaded["port"] == 50123

    remove_connection_descriptor()
    assert not desc_path.exists()


def test_decode_request_validation() -> None:
    now = 1_700_000_000.0
    valid = encode_message(
        {
            "protocol_version": PROTOCOL_VERSION,
            "request_id": "req-1",
            "token": "secret",
            "operation": "ping",
            "args": {},
            "timestamp": now,
        }
    ).strip()
    req = decode_request(valid, now=now)
    assert req.operation == "ping"

    # Protocol mismatch
    bad_proto = json.dumps({
        "protocol_version": "9.9",
        "request_id": "r",
        "token": "t",
        "operation": "ping",
        "timestamp": now,
    }).encode()
    with pytest.raises(BridgeProtocolError) as exc:
        decode_request(bad_proto, now=now)
    assert exc.value.code == "PROTOCOL_MISMATCH"

    # Expired request
    expired = json.dumps({
        "protocol_version": PROTOCOL_VERSION,
        "request_id": "r2",
        "token": "t",
        "operation": "ping",
        "timestamp": now - 500,
    }).encode()
    with pytest.raises(BridgeProtocolError) as exc2:
        decode_request(expired, now=now)
    assert exc2.value.code == "REQUEST_EXPIRED"

    # Oversized payload
    with pytest.raises(BridgeProtocolError) as exc3:
        decode_request(b"x" * (MAX_MESSAGE_BYTES + 1), now=now)
    assert exc3.value.code == "PAYLOAD_TOO_LARGE"


def test_bounded_queue_replay_and_capacity() -> None:
    q = BoundedRequestQueue(max_depth=2, replay_window=10)
    r1 = BridgeRequest(PROTOCOL_VERSION, "id-1", "tok", "ping", {}, 1.0)
    r2 = BridgeRequest(PROTOCOL_VERSION, "id-2", "tok", "ping", {}, 1.0)
    r3 = BridgeRequest(PROTOCOL_VERSION, "id-3", "tok", "ping", {}, 1.0)

    q.enqueue(1, r1, 1.0)
    with pytest.raises(BridgeProtocolError) as dup:
        q.enqueue(1, r1, 1.0)
    assert dup.value.code == "DUPLICATE_REQUEST_ID"

    q.enqueue(1, r2, 1.0)
    with pytest.raises(BridgeProtocolError) as full:
        q.enqueue(1, r3, 1.0)
    assert full.value.code == "QUEUE_FULL"


def test_redact_sensitive() -> None:
    msg = '{"token":"super-secret-value"} Bearer abcdef12345'
    redacted = redact_sensitive(msg)
    assert "super-secret-value" not in redacted
    assert "abcdef12345" not in redacted


def test_listener_rejects_bad_token_and_processes_valid_request() -> None:
    srv = LoopbackBridgeServer(host="127.0.0.1", port=0, token="good-token", session_id="s1")
    port = srv.start()
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=2.0) as sock:
            bad_req = encode_message(
                {
                    "protocol_version": PROTOCOL_VERSION,
                    "request_id": "bad-auth",
                    "token": "bad-token",
                    "operation": "ping",
                    "args": {},
                    "timestamp": time.time(),
                }
            )
            sock.sendall(bad_req)
            for _ in range(10):
                srv.poll_once(lambda op, args: {"op": op})
                time.sleep(0.01)
            resp = json.loads(sock.recv(4096).decode("utf-8").strip())
            assert resp["ok"] is False
            assert resp["error"]["code"] == "AUTH_FAILED"

        with socket.create_connection(("127.0.0.1", port), timeout=2.0) as sock2:
            good_req = encode_message(
                {
                    "protocol_version": PROTOCOL_VERSION,
                    "request_id": "good-1",
                    "token": "good-token",
                    "operation": "ping",
                    "args": {},
                    "timestamp": time.time(),
                }
            )
            sock2.sendall(good_req)
            for _ in range(10):
                srv.poll_once(lambda op, args: {"pong": True, "op": op})
                time.sleep(0.01)
            resp2 = json.loads(sock2.recv(4096).decode("utf-8").strip())
            assert resp2["ok"] is True
            assert resp2["result"]["pong"] is True
    finally:
        srv.stop()

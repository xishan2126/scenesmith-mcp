"""Non-blocking loopback-only TCP bridge listener polled on the main thread."""

from __future__ import annotations

import ipaddress
import select
import socket
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from .auth import verify_token
from .protocol import (
    MAX_CLIENTS,
    MAX_MESSAGE_BYTES,
    BridgeProtocolError,
    BridgeRequest,
    encode_message,
    make_error_response,
    make_success_response,
)
from .request_queue import BoundedRequestQueue

OperationHandler = Callable[[str, dict[str, Any]], dict[str, Any]]


def is_loopback_host(host: str) -> bool:
    """Return True only for explicit loopback IP addresses or localhost."""
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


@dataclass
class _ClientState:
    client_id: int
    sock: socket.socket
    recv_buf: bytearray = field(default_factory=bytearray)
    send_buf: bytearray = field(default_factory=bytearray)
    close_after_send: bool = False


class LoopbackBridgeServer:
    """Single-threaded non-blocking loopback server designed for ``bpy.app.timers``."""

    def __init__(
        self,
        *,
        host: str = "127.0.0.1",
        port: int = 0,
        token: str,
        session_id: str,
        max_clients: int = MAX_CLIENTS,
        max_queue_depth: int = 32,
    ) -> None:
        if not is_loopback_host(host):
            raise ValueError(f"Refusing non-loopback bridge host '{host}'. Only loopback hosts are permitted.")
        if not token:
            raise ValueError("Bridge token must be non-empty.")

        self.host = host
        self.requested_port = port
        self.token = token
        self.session_id = session_id
        self.max_clients = max_clients
        self.queue = BoundedRequestQueue(max_depth=max_queue_depth)
        self._server_sock: socket.socket | None = None
        self._clients: dict[int, _ClientState] = {}
        self._next_client_id = 1
        self.bound_port: int | None = None
        self.last_error: str | None = None
        self.last_request_summary: str | None = None

    @property
    def is_running(self) -> bool:
        return self._server_sock is not None

    def start(self) -> int:
        """Bind and listen on loopback using non-blocking socket I/O."""
        if self._server_sock is not None:
            return self.bound_port or 0
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((self.host, self.requested_port))
        sock.listen(self.max_clients)
        sock.setblocking(False)
        self._server_sock = sock
        self.bound_port = int(sock.getsockname()[1])
        self.last_error = None
        return self.bound_port

    def stop(self) -> None:
        """Close all client sockets and the listening socket cleanly."""
        self.queue.clear()
        for state in list(self._clients.values()):
            try:
                state.sock.close()
            except OSError:
                pass
        self._clients.clear()
        if self._server_sock is not None:
            try:
                self._server_sock.close()
            except OSError:
                pass
            self._server_sock = None
        self.bound_port = None

    def poll_once(
        self,
        handler: OperationHandler,
        *,
        max_accepts_per_tick: int = 4,
        max_ops_per_tick: int = 4,
        tick_budget_seconds: float = 0.15,
    ) -> int:
        """Accept connections, read bounded frames, execute up to ``max_ops_per_tick``, and flush."""
        if self._server_sock is None:
            return 0

        start_ts = time.monotonic()
        self._accept_pending(max_accepts_per_tick)
        self._read_from_clients()
        executed = self._process_queue(handler, max_ops_per_tick, start_ts, tick_budget_seconds)
        self._flush_clients()
        return executed

    def _accept_pending(self, max_accepts: int) -> None:
        assert self._server_sock is not None
        for _ in range(max_accepts):
            try:
                conn, addr = self._server_sock.accept()
            except BlockingIOError:
                break
            except OSError:
                break

            peer_ip = addr[0] if addr else ""
            if not is_loopback_host(peer_ip) or len(self._clients) >= self.max_clients:
                try:
                    conn.close()
                except OSError:
                    pass
                continue

            conn.setblocking(False)
            cid = self._next_client_id
            self._next_client_id += 1
            self._clients[cid] = _ClientState(client_id=cid, sock=conn)

    def _read_from_clients(self) -> None:
        if not self._clients:
            return
        sockets = [c.sock for c in self._clients.values()]
        try:
            readable, _, errored = select.select(sockets, [], sockets, 0)
        except (OSError, ValueError):
            return

        sock_to_id = {c.sock: cid for cid, c in self._clients.items()}
        for sock in errored:
            cid = sock_to_id.get(sock)
            if cid is not None:
                self._drop_client(cid)

        for sock in readable:
            cid = sock_to_id.get(sock)
            if cid is None or cid not in self._clients:
                continue
            state = self._clients[cid]
            try:
                chunk = sock.recv(65536)
            except BlockingIOError:
                continue
            except OSError:
                self._drop_client(cid)
                continue

            if not chunk:
                self._drop_client(cid)
                continue

            state.recv_buf.extend(chunk)
            if len(state.recv_buf) > MAX_MESSAGE_BYTES + 1024 and b"\n" not in state.recv_buf:
                self._enqueue_error(state, "", "PAYLOAD_TOO_LARGE", "Frame exceeded maximum message size.", close=True)
                continue

            self._drain_frames(state)

    def _drain_frames(self, state: _ClientState) -> None:
        from .protocol import decode_request

        while True:
            newline_idx = state.recv_buf.find(b"\n")
            if newline_idx == -1:
                break
            line = bytes(state.recv_buf[:newline_idx])
            del state.recv_buf[: newline_idx + 1]
            if not line.strip():
                continue

            req_id_hint = ""
            try:
                req: BridgeRequest = decode_request(line)
                req_id_hint = req.request_id
                if not verify_token(req.token, self.token):
                    raise BridgeProtocolError("AUTH_FAILED", "Invalid bridge authentication token.")
                self.queue.enqueue(state.client_id, req, time.time())
            except BridgeProtocolError as exc:
                close_conn = exc.code in {"PAYLOAD_TOO_LARGE", "AUTH_FAILED"}
                self._enqueue_error(state, req_id_hint, exc.code, exc.message, exc.details, close=close_conn)
                if close_conn:
                    break

    def _process_queue(
        self,
        handler: OperationHandler,
        max_ops: int,
        start_ts: float,
        tick_budget_seconds: float,
    ) -> int:
        executed = 0
        while executed < max_ops:
            if executed > 0 and (time.monotonic() - start_ts) >= tick_budget_seconds:
                break
            item = self.queue.pop_next()
            if item is None:
                break
            executed += 1
            state = self._clients.get(item.client_id)
            if state is None:
                continue
            req = item.request
            self.last_request_summary = f"{req.operation} ({req.request_id[:12]})"
            try:
                result = handler(req.operation, req.args)
                resp = make_success_response(req.request_id, result)
                state.send_buf.extend(encode_message(resp.to_dict()))
            except BridgeProtocolError as exc:
                self.last_error = f"{exc.code}: {exc.message}"
                self._enqueue_error(state, req.request_id, exc.code, exc.message, exc.details)
            except Exception as exc:
                self.last_error = f"EXECUTION_ERROR: {type(exc).__name__}"
                self._enqueue_error(
                    state,
                    req.request_id,
                    "EXECUTION_ERROR",
                    f"Unhandled operation error: {type(exc).__name__}: {exc}",
                )
        return executed

    def _enqueue_error(
        self,
        state: _ClientState,
        request_id: str,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
        close: bool = False,
    ) -> None:
        resp = make_error_response(request_id, code, message, details)
        try:
            state.send_buf.extend(encode_message(resp.to_dict()))
        except BridgeProtocolError:
            pass
        if close:
            state.close_after_send = True

    def _flush_clients(self) -> None:
        for cid in list(self._clients.keys()):
            state = self._clients.get(cid)
            if state is None:
                continue
            if state.send_buf:
                try:
                    sent = state.sock.send(bytes(state.send_buf))
                    if sent > 0:
                        del state.send_buf[:sent]
                except BlockingIOError:
                    continue
                except OSError:
                    self._drop_client(cid)
                    continue
            if state.close_after_send and not state.send_buf:
                self._drop_client(cid)

    def _drop_client(self, cid: int) -> None:
        state = self._clients.pop(cid, None)
        if state is not None:
            try:
                state.sock.close()
            except OSError:
                pass

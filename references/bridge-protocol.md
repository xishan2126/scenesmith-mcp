# SceneSmith MCP — Bridge Protocol Specification (`v1.0`)

## Transport & Endpoint Discovery

- **Bind address:** Strictly `127.0.0.1` (IPv4 loopback). Non-loopback bind hosts are rejected.
- **Port:** Ephemeral OS-assigned TCP port (`0`) by default.
- **Connection descriptor:** `bridge_connection.json` stored in the extension user config directory (or `SCENESMITH_CONFIG_DIR` when overridden for tests):
  ```json
  {
    "protocol_version": "1.0",
    "host": "127.0.0.1",
    "port": 54321,
    "token": "<32-byte urlsafe random bearer token>",
    "session_id": "<16-byte hex session id>",
    "pid": 12345,
    "started_at": 1764324700.0,
    "blender_version": "5.2.1"
  }
  ```
- **Permissions:** `0o600` applied on platforms supporting POSIX mode bits. Removed cleanly on Stop/unregister/exit.

## Framing & Limits

- **Encoding:** UTF-8 JSON object terminated by a single `\n` (`0x0a`).
- **Max message size:** `1_048_576` bytes (1 MiB) per frame. Oversized frames return `PAYLOAD_TOO_LARGE` and close the connection.
- **Max active clients:** `4` concurrent local sockets.
- **Max request queue depth:** `32` pending requests.
- **Request TTL:** `60.0` seconds from receipt/timestamp; stale requests return `REQUEST_EXPIRED`.
- **Replay protection:** Seen `request_id` strings are tracked in a bounded LRU/ring window (`256` entries) per session; duplicates return `DUPLICATE_REQUEST_ID`.
- **Main-thread execution budget:** Timer callback polls at `0.02s` intervals and processes up to `4` queued operations per tick within a `0.15s` soft tick budget.

## Request & Response Envelopes

### Request
```json
{
  "protocol_version": "1.0",
  "request_id": "req-1234",
  "token": "<bearer-token>",
  "operation": "get_scene_summary",
  "args": {},
  "timestamp": 1764324700.0
}
```

### Success Response
```json
{
  "protocol_version": "1.0",
  "request_id": "req-1234",
  "ok": true,
  "result": { "...": "..." },
  "error": null
}
```

### Error Response
```json
{
  "protocol_version": "1.0",
  "request_id": "req-1234",
  "ok": false,
  "result": null,
  "error": {
    "code": "AUTH_FAILED",
    "message": "Invalid or missing bridge authentication token.",
    "details": {}
  }
}
```

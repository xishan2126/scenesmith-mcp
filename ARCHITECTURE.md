# SceneSmith MCP — Architecture

> **Disclaimer:** SceneSmith MCP is an independent third-party project. It is not affiliated with, endorsed by, or an official product of Blender or the Blender Foundation.

## 1. System Overview

SceneSmith MCP separates **agent workflow guidance**, **MCP protocol handling**, and **Blender API execution** into three explicit layers:

```text
MCP Host (Antigravity / Claude Code / MCP Client)
        │  MCP over stdio (JSON-RPC; official Python MCP SDK)
        ▼
SceneSmith MCP Server (mcp-server/src/scenesmith_mcp/)
  ├── Pydantic input/output schemas (schemas.py)
  ├── Typed tool handlers (tools/)
  ├── Read-only MCP resources (resources.py) & prompts (prompts.py)
  └── Authenticated loopback bridge client (bridge_client.py)
        │  127.0.0.1 ephemeral port, length-prefixed/newline JSON, bearer token
        ▼
SceneSmith Blender Extension (addon/scenesmith_mcp/)
  ├── Non-blocking loopback TCP listener (bridge/listener.py)
  ├── Constant-time token & protocol validation (bridge/auth.py, bridge/protocol.py)
  ├── Bounded request queue (bridge/request_queue.py)
  ├── Main-thread bpy.app.timers poller (bridge/timer.py)
  └── Allowlisted typed bpy operation handlers (operations/)
        │
        ▼
Active Blender Session (.blend scene data, undo stack, operators)
```

## 2. Threading and Main-Thread Safety

Blender's Python API (`bpy`) is **not thread-safe**. Background threads calling `bpy` can corrupt scene state or crash Blender.

SceneSmith MCP avoids persistent background worker threads inside the Blender add-on:
- `bridge/listener.py` creates a non-blocking `socket.AF_INET` TCP socket bound strictly to `127.0.0.1` (default port `0`, letting the OS assign an ephemeral port).
- `bridge/timer.py` registers a lightweight `bpy.app.timers.register` callback polling `select`/non-blocking sockets on Blender's **main thread**.
- Each timer tick enforces strict limits (`MAX_ACCEPTS_PER_TICK`, `MAX_BYTES_PER_READ`, `MAX_OPS_PER_TICK`, and `MAX_TICK_BUDGET_SECONDS`) so Blender's UI remains responsive.
- On Stop, add-on unregister, or Blender exit (`atexit` + `bpy.app.handlers`), all client sockets, the listener socket, the timer callback, and the connection descriptor file are cleanly torn down.

## 3. Bridge Protocol Contract (`v1.0`)

- **Transport:** Loopback TCP (`127.0.0.1` only; any non-loopback bind host is rejected).
- **Framing:** UTF-8 JSON lines (`\n`-delimited) capped at `MAX_MESSAGE_BYTES` (1 MiB).
- **Connection descriptor:** Written at bridge start to the extension user config directory (`bridge_connection.json`, `0o600` permissions where supported; overrideable via `SCENESMITH_CONFIG_DIR` for isolated testing). Contains `protocol_version`, `host`, `port`, `token`, `session_id`, `pid`, `started_at`, `blender_version`.
- **Request envelope:**
  ```json
  {
    "protocol_version": "1.0",
    "request_id": "uuid-or-unique-id",
    "token": "<per-session-bearer-token>",
    "operation": "ping",
    "args": {},
    "timestamp": 1764324700.0
  }
  ```
- **Response envelope:**
  ```json
  {
    "protocol_version": "1.0",
    "request_id": "uuid-or-unique-id",
    "ok": true,
    "result": {},
    "error": null
  }
  ```
  On failure:
  ```json
  {
    "protocol_version": "1.0",
    "request_id": "uuid-or-unique-id",
    "ok": false,
    "result": null,
    "error": {
      "code": "ERROR_CODE",
      "message": "Human-readable explanation",
      "details": {}
    }
  }
  ```
- **Error codes:** `AUTH_FAILED`, `PROTOCOL_MISMATCH`, `PAYLOAD_TOO_LARGE`, `MALFORMED_JSON`, `DUPLICATE_REQUEST_ID`, `REQUEST_EXPIRED`, `QUEUE_FULL`, `UNKNOWN_OPERATION`, `CATEGORY_DISABLED`, `VALIDATION_ERROR`, `CONFIRMATION_REQUIRED`, `CONFIRMATION_INVALID`, `SCENE_STATE_CHANGED`, `PATH_REJECTED`, `BLENDER_BUSY`, `NOT_SUPPORTED`, `EXECUTION_ERROR`.

## 4. Dry-Run and Confirmation Token Flow

Mutating operations with destructive or high-impact side effects (`delete_objects`, `apply_modifier`, `merge_vertices`, `organize_collections`, `rename_objects`, `export_asset` onto an existing file, `render_scene`, `save_checkpoint` overwrite) follow a two-phase flow:
1. **Dry-run (`confirm_token=None`):** Computes the change plan and returns `requires_confirmation: true`, impact summary, and a single-use `confirm_token` valid for 120 seconds.
2. **Commit (`confirm_token="..."`):** Validates that the token exists, is unused, has not expired, matches `(operation, canonical_args_hash, session_id)`, and matches the current scene state fingerprint. Any mismatch returns `CONFIRMATION_INVALID` or `SCENE_STATE_CHANGED`.

## 5. MCP Server Design

- Uses the official Python `mcp` SDK (`stdio` transport).
- `stdout` is strictly reserved for JSON-RPC MCP traffic; all server logs go to `stderr` with token/path redaction.
- Exposes **39 typed tools** (`scenesmith.*`), **5 read-only resources** (`scenesmith://*`), and **4 reusable prompts**.
- **94 Agent Skills** live in `.agents/skills/<skill-name>/SKILL.md` as filesystem instructions composing these 39 tools—never registered as 94 separate MCP tools.

## 6. Version & Compatibility Strategy

- **Tested runtime:** Blender `5.2.1 LTS` (Python `3.13`).
- `blender_manifest.toml` sets `blender_version_min = "5.2.0"` because 5.2.1 LTS is the lowest version verified by automated tests in this environment.
- Blender `4.2 LTS` / `4.5 LTS` / `5.1+` Blender Lab MCP interoperability are documented in `references/blender-version-matrix.md` as compatibility targets pending direct test runs.

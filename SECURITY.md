# Security Policy & Threat Model

SceneSmith MCP is designed around **constrained, inspectable, local-only automation** for Blender. Security controls are mandatory release gates.

## Core Security Guarantees

1. **No Arbitrary Code Execution**
   - No MCP tool or bridge operation accepts raw Python code, expressions, shell commands, or arbitrary `bpy` attribute paths.
   - `eval`, `exec`, `compile`, `subprocess`, and dynamic module imports from model inputs are prohibited in both the Blender add-on and MCP server.

2. **Loopback-Only Authenticated Bridge**
   - The Blender add-on bridge listens exclusively on `127.0.0.1` (loopback) using an OS-assigned ephemeral port (`port = 0`).
   - Any attempt to configure a non-loopback bind address (`0.0.0.0`, LAN IP, hostname) is rejected.
   - A fresh cryptographically random bearer token (`secrets.token_urlsafe(32)`) is generated on every bridge start, stored only in the local user extension config directory (`0o600` permissions on POSIX), and verified in constant time (`hmac.compare_digest`).
   - Tokens are never saved into `.blend` files, Git commits, UI error popups, or logs.

3. **Bounded Protocol & DoS Protections**
   - Message frames are capped at 1 MiB.
   - Client connections, request queue depth, per-tick operations, and request TTL are bounded.
   - Duplicate `request_id` values within the active replay window are rejected.
   - Unauthenticated, malformed, expired, or unsupported protocol requests return structured errors and drop cleanly.

4. **Allowlisted Operations & Category Gates**
   - Every operation maps to an explicit Python handler and strict Pydantic/allowlist validation.
   - Users can independently toggle category permissions in add-on preferences (`allow_modeling`, `allow_export`, `allow_rendering`, `allow_destructive`).

5. **Dry-Run & State-Bound Confirmation Tokens**
   - Destructive or overwriting actions require a dry-run preview first, returning a short-lived, single-use confirmation token bound to the operation, canonical arguments, bridge session, and scene state fingerprint.
   - If the user edits the scene between dry-run and execution, the stale confirmation token is rejected (`SCENE_STATE_CHANGED`).

6. **Path Safety**
   - All file paths (`export_asset`, `save_checkpoint`, `connect_texture`, `render_scene`) are normalized and validated.
   - Null bytes, Windows device names (`CON`, `PRN`, `NUL`, `COM1`, etc.), `\\.\` / `\\?\` device prefixes, UNC network shares (`\\host\share`), and unapproved traversal patterns are rejected (`PATH_REJECTED`).
   - `save_checkpoint` defaults to versioned filenames (`_v001`, `_v002`, ...) and never silently overwrites existing files.

7. **No Telemetry & Local Privacy**
   - Zero analytics, crash uploads, or external network calls.
   - Dependency inspection (`get_project_dependencies`) returns path/metadata summaries only—never binary file contents.
   - Logs redact bearer tokens and sensitive strings.

## Reporting a Vulnerability

If you discover a security issue in SceneSmith MCP:
- **Do not** open a public issue with exploit details or local secrets.
- Report privately to the project maintainers with reproduction steps, affected version, and Blender/OS details.
- Verify no personal paths, tokens, or `.blend` files are included in reports.

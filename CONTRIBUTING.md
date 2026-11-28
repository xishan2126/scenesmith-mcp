# Contributing to SceneSmith MCP

Thank you for contributing to **SceneSmith MCP** (third-party Blender extension + MCP stdio server + 94 Agent Skills).

## Rules for Contributors

1. **No arbitrary code execution:** Never introduce tools or parameters accepting raw Python, shell commands, `eval`, `exec`, `compile`, or arbitrary `bpy` attribute traversal.
2. **Preserve Blender main-thread safety:** The Blender add-on must never call `bpy` from background worker threads.
3. **Protect secrets and user privacy:** Never commit bridge tokens, `.blend` files, personal paths, or render outputs.
4. **Keep schemas, handlers, skills, and docs synchronized:** Any tool added or updated must match `mcp-server`, `addon/scenesmith_mcp`, `references/tool-catalog.md`, and `scripts/validate_tool_catalog.py`.

## Development Setup

```bash
uv venv
uv pip install -e ./mcp-server pytest ruff pyyaml
pytest
python scripts/validate_skills.py
python scripts/validate_tool_catalog.py
```

## Pull Request Checklist

- [ ] `ruff check` passes cleanly.
- [ ] `pytest` unit and integration tests pass.
- [ ] `scripts/validate_skills.py` passes (94 unique valid skills).
- [ ] `scripts/validate_tool_catalog.py` passes.
- [ ] `blender --command extension validate addon/scenesmith_mcp` passes when Blender is installed.

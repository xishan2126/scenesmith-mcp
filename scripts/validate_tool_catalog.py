"""Verify alignment across MCP server tools, Blender bridge handlers, and docs."""

from __future__ import annotations

import ast
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp-server" / "src"))

from scenesmith_mcp.schemas import TOOL_CATALOG  # noqa: E402
from scenesmith_mcp.server import create_server  # noqa: E402


def _extract_addon_operations() -> set[str]:
    """Read OPERATION_HANDLERS keys from addon/scenesmith_mcp/operations/__init__.py via AST."""
    ops_init = ROOT / "addon" / "scenesmith_mcp" / "operations" / "__init__.py"
    tree = ast.parse(ops_init.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        target_name = None
        value_node = None
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            target_name = node.target.id
            value_node = node.value
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target_name = node.targets[0].id
            value_node = node.value

        if target_name == "OPERATION_HANDLERS" and isinstance(value_node, ast.Dict):
            keys = set()
            for key in value_node.keys:
                if isinstance(key, ast.Constant) and isinstance(key.value, str):
                    keys.add(f"scenesmith.{key.value}")
            return keys
    return set()


def validate_catalog() -> list[str]:
    errors: list[str] = []
    server = create_server()
    registered_tools = asyncio.run(server.list_tools())
    registered_names = {t.name for t in registered_tools}
    catalog_names = set(TOOL_CATALOG)

    if len(TOOL_CATALOG) != 39:
        errors.append(f"Expected 39 tools in TOOL_CATALOG, found {len(TOOL_CATALOG)}.")
    if registered_names != catalog_names:
        errors.append(
            f"Mismatch between registered MCP tools and TOOL_CATALOG: "
            f"missing={sorted(catalog_names - registered_names)}, "
            f"extra={sorted(registered_names - catalog_names)}"
        )

    addon_ops = _extract_addon_operations()
    if addon_ops != catalog_names:
        errors.append(
            f"Mismatch between addon OPERATION_HANDLERS and TOOL_CATALOG: "
            f"missing={sorted(catalog_names - addon_ops)}, "
            f"extra={sorted(addon_ops - catalog_names)}"
        )

    doc_path = ROOT / "references" / "tool-catalog.md"
    if not doc_path.is_file():
        errors.append("Missing references/tool-catalog.md")
    else:
        doc_text = doc_path.read_text(encoding="utf-8")
        for tool_name in sorted(catalog_names):
            if f"`{tool_name}`" not in doc_text:
                errors.append(f"references/tool-catalog.md is missing '{tool_name}'.")

    resources = asyncio.run(server.list_resources())
    prompts = asyncio.run(server.list_prompts())
    if len(resources) != 5:
        errors.append(f"Expected 5 MCP resources, found {len(resources)}.")
    if len(prompts) != 4:
        errors.append(f"Expected 4 MCP prompts, found {len(prompts)}.")

    return errors


def main() -> int:
    errors = validate_catalog()
    if errors:
        print(f"Tool catalog validation FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("OK: 39 MCP tools, 39 bridge handlers, 5 resources, 4 prompts, and docs are aligned.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

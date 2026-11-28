"""Unit tests for MCP Pydantic schemas and server registration."""

from __future__ import annotations

import asyncio

import pytest
from pydantic import ValidationError
from scenesmith_mcp.schemas import (
    TOOL_CATALOG,
    ConfigureRenderArgs,
    CreatePrimitiveArgs,
    DeleteObjectsArgs,
    SetFrameRangeArgs,
)
from scenesmith_mcp.server import create_server


def test_schema_bounds_and_strictness() -> None:
    with pytest.raises(ValidationError):
        CreatePrimitiveArgs(primitive_type="CUBE", size=99999.0)

    with pytest.raises(ValidationError):
        CreatePrimitiveArgs(primitive_type="CUBE", unknown_field="oops")  # type: ignore[call-arg]

    with pytest.raises(ValidationError):
        ConfigureRenderArgs(resolution_x=99999)

    with pytest.raises(ValidationError):
        DeleteObjectsArgs(names=[f"Obj_{i}" for i in range(101)])

    with pytest.raises(ValidationError):
        SetFrameRangeArgs(frame_start=10, frame_end=5)


def test_server_exposes_exact_catalog() -> None:
    server = create_server()
    tools = asyncio.run(server.list_tools())
    resources = asyncio.run(server.list_resources())
    prompts = asyncio.run(server.list_prompts())

    assert len(tools) == 39
    assert {t.name for t in tools} == set(TOOL_CATALOG)
    assert len(resources) == 5
    assert {str(r.uri) for r in resources} == {
        "scenesmith://scene/summary",
        "scenesmith://scene/objects",
        "scenesmith://scene/render-settings",
        "scenesmith://project/dependencies",
        "scenesmith://capabilities",
    }
    assert len(prompts) == 4

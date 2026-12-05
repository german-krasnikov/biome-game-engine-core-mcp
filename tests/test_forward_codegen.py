"""Contract between a forwarded DSL tool and the native bridge registration."""
import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from pydantic import TypeAdapter, ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dsl"))
import forward_codegen  # noqa: E402


def test_forward_registration_uses_declared_target_and_strict_parameter(monkeypatch):
    arg = dict(name="x", type="float", description="Coordinate", required=True, internal_name=None)
    record = dict(name="move", effect="RW_IDEM", func="place", forward=True, level="ALWAYS",
                  category="SCENE", summary="Move object", tags=[], args=[arg])
    monkeypatch.setattr(forward_codegen, "read_tool_catalog", lambda *_: [record])
    module = {}
    exec(forward_codegen.render_forward_tools(Path("tool.biome")), module)
    registered = {}

    def tool(**options):
        def register(fn):
            registered.update(fn=fn, **options)
            return fn
        return register

    bridge = SimpleNamespace(place=AsyncMock(return_value="moved"))
    async def invoke(fn, **args):
        return await fn(**args)
    module["register_all"](SimpleNamespace(tool=tool), bridge, invoke)
    call = registered["fn"]
    assert module["TOOL_SPECS"]["move"]["args"] == {"x": {"type": "float", "required": True}}
    assert registered["annotations"].idempotent_hint
    assert not registered["annotations"].destructive_hint
    assert asyncio.run(call(x=2.5)) == "moved"
    bridge.place.assert_awaited_once_with(x=2.5)
    adapter = TypeAdapter(call.__annotations__["x"])
    for value in ("2.5", float("nan")):
        with pytest.raises(ValidationError):
            adapter.validate_python(value)

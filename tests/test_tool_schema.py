"""TDD tests for ToolSchema / ArgSchema / ToolEffect."""
from __future__ import annotations

import pytest


def test_tool_effect_enum_values():
    from biome_editor.tool_schema import ToolEffect
    assert ToolEffect.RO.value == "RO"
    assert ToolEffect.RW.value == "RW"


def test_arg_schema_required_no_default():
    from biome_editor.tool_schema import ArgSchema
    arg = ArgSchema(name="path", type="str")
    assert arg.name == "path"
    assert arg.type == "str"
    assert arg.default is None
    assert arg.description == ""
    assert arg.internal_name is None


def test_arg_schema_with_default_and_description():
    from biome_editor.tool_schema import ArgSchema
    arg = ArgSchema(name="count", type="int", default="5", description="how many")
    assert arg.default == "5"
    assert arg.description == "how many"


def test_arg_schema_with_internal_name():
    from biome_editor.tool_schema import ArgSchema
    arg = ArgSchema(name="node_path", type="str", internal_name="path")
    assert arg.internal_name == "path"


def test_tool_schema_minimal():
    from biome_editor.tool_schema import ToolEffect, ToolSchema
    t = ToolSchema(name="get_node", category="NODES", effect=ToolEffect.RO, summary="Get a node")
    assert t.name == "get_node"
    assert t.category == "NODES"
    assert t.effect == ToolEffect.RO
    assert t.summary == "Get a node"
    assert t.args == []
    assert t.forward is False
    assert t.level == 5
    assert t.tags == []
    assert t.blast is None
    assert t.expect is None
    assert t.reads == []
    assert t.actions == []


def test_tool_schema_full_fields():
    from biome_editor.tool_schema import ArgSchema, ToolEffect, ToolSchema
    arg = ArgSchema(name="path", type="str", description="node path")
    t = ToolSchema(
        name="set_prop",
        category="PROPS",
        effect=ToolEffect.RW,
        summary="Set property",
        args=[arg],
        forward=True,
        handler="GodotBridge",
        module="nodes",
        func="set_property",
        cmd="set_prop",
        level=3,
        tags=["mutation"],
        blast=10,
        expect="ok",
        reads=["scene"],
        actions=["write"],
    )
    assert t.forward is True
    assert t.handler == "GodotBridge"
    assert t.blast == 10
    assert t.tags == ["mutation"]
    assert len(t.args) == 1
    assert t.args[0].name == "path"


def test_tool_schema_level_always():
    from biome_editor.tool_schema import ToolEffect, ToolSchema
    t = ToolSchema(name="ping", category="SYSTEM", effect=ToolEffect.RO, summary="Ping", level="ALWAYS")
    assert t.level == "ALWAYS"


def test_tool_schema_exported_from_package():
    from biome_editor import ArgSchema, ToolEffect, ToolSchema
    t = ToolSchema(name="x", category="Y", effect=ToolEffect.RO, summary="s")
    assert t is not None
    a = ArgSchema(name="n", type="str")
    assert a is not None

import json
import sys
from contextlib import asynccontextmanager

import pytest
from biome_mcp.cli.engine import engine_cli
from biome_mcp.mcp.agent_catalog import AGENT_TOOLS
from biome_mcp.mcp.skills import BatchSkill
from fastmcp import Client
from fastmcp.server.auth import require_scopes
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
from fastmcp.skills.client import SkillsClientExtension
from fastmcp.utilities.tests import asgi_server
from pydantic import StrictInt

from biome_editor.engine_profile import create_engine_server, normalize_catalog, register_engine_surface
from biome_editor.plugins import register_domains

BATCH = BatchSkill("engine-batch", "Chain test commands.", "# Batch\n\nRead the scene tree.\n")


def catalog():
    return {
        "get_scene_tree": {
            "category": "SCENE", "summary": "Read the tree", "effect": "RO",
            "args": [{"name": "depth", "type": "int", "required": False, "default": 1}],
        },
        "secret_tree": {
            "category": "PRIVATE", "summary": "Private tree details", "effect": "RO", "args": {},
        },
    }


def test_normalize_catalog_preserves_required_and_default_semantics():
    args = [
        {"name": "path", "type": "str", "required": True, "default": None, "internal_name": "p"},
        {"name": "nullable", "type": "str", "required": False, "default": None},
        {"name": "enabled", "type": "bool", "required": False, "default": False},
    ]
    original = {
        "ordered": {"args": args},
        "named": {"args": {"options": {"type": "list", "default": []}, "mode": {"type": "str"}}},
    }
    normalized = normalize_catalog(original)
    assert normalized["ordered"]["args"] == {
        "path": {"type": "str", "required": True, "internal_name": "p"},
        "nullable": {"type": "str", "required": False, "default": None},
        "enabled": {"type": "bool", "required": False, "default": False},
    }
    assert normalized["named"]["args"]["mode"] == {"type": "str", "required": True}
    normalized["named"]["args"]["options"]["default"].append("local")
    assert original["named"]["args"]["options"]["default"] == []
    assert args[0]["default"] is None
    with pytest.raises(ValueError, match="duplicate argument path"):
        normalize_catalog({"invalid": {"args": [args[0], args[0]]}})


@pytest.mark.asyncio
@pytest.mark.parametrize("compact", [False, True])
async def test_profiles_keep_native_schema_validation_and_skill(compact):
    lifecycle = []

    @asynccontextmanager
    async def lifespan(_server):
        lifecycle.append("start")
        try:
            yield
        finally:
            lifecycle.append("stop")

    def description(name, schema):
        if name == "get_scene_tree":
            schema["properties"]["depth"]["description"] = "One engine-specific option"

    server = create_engine_server(
        "engine", compact=compact, catalog=catalog(), lifespan=lifespan,
        schema_hooks=(description,), version="1.2.3",
    )

    @server.tool()
    def get_scene_tree(depth: StrictInt = 1) -> dict:
        return {"depth": depth}

    register_engine_surface(server, batch=BATCH)
    async with Client(server, extensions=[SkillsClientExtension()]) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
        assert tools.keys() == (AGENT_TOOLS if compact else {"get_scene_tree"})
        if compact:
            descriptor = await client.call_tool("tool_help", {"tool": "get_scene_tree", "full": True})
            schema = json.loads(descriptor.content[0].text)["inputSchema"]
            result = await client.call_tool("read_game_tool", {"tool": "get_scene_tree", "args": {"depth": 2}})
            assert result.content[0].text == "depth: 2"
        else:
            schema = tools["get_scene_tree"].input_schema
            result = await client.call_tool("get_scene_tree", {"depth": 2})
            assert result.structured_content == {"depth": 2}
        assert schema["properties"]["depth"]["description"] == "One engine-specific option"
        invalid = await client.call_tool("get_scene_tree", {"bogus": 1}, raise_on_error=False)
        assert invalid.is_error and "unknown argument" in invalid.content[0].text
        skill = await client.read_skill(f"skill://{BATCH.name}/SKILL.md")
        assert BATCH.instructions.strip() in skill.files["SKILL.md"].decode()
        assert (await client.read_resource(f"biome://skills/{BATCH.name}"))[0].text == BATCH.instructions
        assert (await client.get_prompt("batch_guide")).messages[0].content.text == BATCH.instructions
        assert (await client.get_prompt("namespace_guide", {"namespace": "SCENE"})).messages[0].content.text == (
            "get_scene_tree [RO] Read the tree"
        )
    assert lifecycle == ["start", "stop"]


@pytest.mark.asyncio
@pytest.mark.parametrize("compact", [False, True])
async def test_domain_auth_reaches_wire_catalog_namespace_and_invocation(compact):
    specs = catalog()
    calls = []
    server = create_engine_server(
        "scoped-engine", catalog=specs, compact=compact,
        auth=StaticTokenVerifier({
            "admin": {"client_id": "admin", "scopes": ["tree:secret"]},
            "guest": {"client_id": "guest", "scopes": []},
        }),
    )

    def register(host, _bridge):
        @host.tool()
        def get_scene_tree(depth: StrictInt = 1) -> dict:
            return {"depth": depth}

        @host.tool(auth=require_scopes("tree:secret"))
        def secret_tree() -> str:
            calls.append("secret")
            return "secret data"

    host = register_domains(server, None, catalog=specs, registrars={"tree": register}, engine="Fixture")
    assert host.get_owned_commands("tree") == ["get_scene_tree", "secret_tree"]
    register_engine_surface(server)
    async with asgi_server(server) as app:
        for token in ("admin", "guest", "admin"):
            allowed = token == "admin"
            async with app.client(auth=token) as client:
                listing = (await client.read_resource("biome://catalog"))[0].text
                assert "get_scene_tree [RO] Read the tree" in listing
                assert ("secret_tree" in listing) is allowed
                prompt = await client.get_prompt("namespace_guide", {"namespace": "PRIVATE"})
                response = prompt.messages[0].content.text
                assert response == (
                    "secret_tree [RO] Private tree details" if allowed else
                    "Namespace 'PRIVATE' not found. Available: SCENE"
                )
                tool = "read_game_tool" if compact else "secret_tree"
                args = {"tool": "secret_tree"} if compact else {}
                result = await client.call_tool(tool, args, raise_on_error=False)
                assert result.is_error is not allowed
    assert calls == ["secret", "secret"]


def test_engine_cli_uses_same_guide_and_depth_capabilities(monkeypatch, capsys):
    class Bridge:
        async def disconnect(self):
            pass

    def create(_bridge):
        server = create_engine_server("engine", catalog=catalog())

        @server.tool()
        def get_scene_tree(depth: StrictInt = 1) -> dict:
            return {"depth": depth}

        register_engine_surface(server, batch=BATCH)
        return server

    monkeypatch.setattr(sys, "argv", ["game", "skills", BATCH.name])
    assert engine_cli(create, Bridge, normalize_catalog(catalog()), batch_skill=BATCH) == 0
    assert capsys.readouterr().out == BATCH.instructions
    monkeypatch.setattr(sys, "argv", ["game", "tree", "--depth", "2"])
    assert engine_cli(create, Bridge, normalize_catalog(catalog())) == 0
    assert capsys.readouterr().out == "depth: 2\n"

"""Third-party tools remain discoverable after registration in either profile."""

import pytest
from biome_mcp.mcp.agent_catalog import AGENT_TOOLS
from fastmcp import Client
from fastmcp.server.auth import require_scopes
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
from fastmcp.utilities.tests import asgi_server

from biome_editor.engine_profile import create_engine_server, register_engine_surface
from biome_editor.interfaces import IPlugin, PluginMeta
from biome_editor.plugins import PluginHost, register_domains

pytestmark = pytest.mark.asyncio


@pytest.mark.parametrize("compact", [False, True])
async def test_extra_plugin_discovery_and_dispatch(compact):
    host = PluginHost()

    class Extra(IPlugin):
        meta = PluginMeta(name="extras", command_prefix="extra")

        def register_commands(self):
            @host.tool(name="extra_read", annotations={"readOnlyHint": True})
            def read(count: int = 2) -> str:
                """Read extra rows."""
                return str(count)

            @host.tool(name="extra_write")
            def write() -> str:
                return "changed"

        def on_domain_reload(self):
            pass

    host.register(Extra())
    server = create_engine_server("engine", compact=compact, catalog={})
    register_domains(server, None, host, catalog={}, registrars={}, engine="engine")
    register_engine_surface(server)
    async with Client(server) as client:
        guide = (await client.read_resource("biome://catalog"))[0].text
        assert "extra_read" in guide and "extra_write" in guide
        assert (await client.call_tool("extra_read", {})).content[0].text == "2"
        if compact:
            found = await client.call_tool("discover_tools", {"query": "extras"})
            assert "extra_read RO" in found.content[0].text
            assert "extra_write RW" in found.content[0].text
            card = await client.call_tool("tool_help", {"tool": "extra_read"})
            assert "count:integer=2" in card.content[0].text
            assert (await client.call_tool("read_game_tool", {"tool": "extra_read"})).content[0].text == "2"
            refused = await client.call_tool("read_game_tool", {"tool": "extra_write"}, raise_on_error=False)
            assert refused.is_error
            assert (await client.call_tool("edit_game_tool", {"tool": "extra_write"})).content[0].text == "changed"


@pytest.mark.parametrize("compact", [False, True])
async def test_plugin_catalog_and_namespace_use_caller_authorization(compact):
    class PrivatePlugin(IPlugin):
        meta = PluginMeta(name="EXTRA_PRIVATE", command_prefix="extra")

        def register_commands(self):
            @host.tool(auth=require_scopes("extra:private"))
            def extra_private() -> str:
                """An undisclosed feature."""
                return "private result"

        def on_domain_reload(self):
            pass

    host = PluginHost()
    host.register(PrivatePlugin())
    server = create_engine_server(
        "plugin-acl", catalog={}, compact=compact, auth=StaticTokenVerifier({
            "admin": {"client_id": "admin", "scopes": ["extra:private"]},
            "guest": {"client_id": "guest", "scopes": []},
        }),
    )
    register_domains(server, None, host, catalog={}, registrars={}, engine="engine")
    register_engine_surface(server)
    async with asgi_server(server) as app:
        for token in ("admin", "guest", "admin"):
            allowed = token == "admin"
            async with app.client(auth=token) as client:
                guide = (await client.read_resource("biome://catalog"))[0].text
                assert ("extra_private [RW]" in guide) is allowed
                namespace = await client.get_prompt("namespace_guide", {"namespace": "EXTRA_PRIVATE"})
                assert ("extra_private [RW]" in namespace.messages[0].content.text) is allowed
                if compact:
                    found = await client.call_tool("discover_tools", {"query": "extra_private"})
                    assert ("extra_private RW" in found.content[0].text) is allowed
                    card = await client.call_tool(
                        "tool_help", {"tool": "extra_private", "full": True}, raise_on_error=False,
                    )
                    assert card.is_error is not allowed
                    tool, args = "edit_game_tool", {"tool": "extra_private"}
                else:
                    assert ("extra_private" in {item.name for item in await client.list_tools()}) is allowed
                    tool, args = "extra_private", {}
                outcome = await client.call_tool(tool, args, raise_on_error=False)
                assert outcome.is_error is not allowed


@pytest.mark.parametrize("name", sorted(AGENT_TOOLS))
async def test_plugin_cannot_claim_reserved_mcp_surface_name(name):
    class Collision(IPlugin):
        meta = PluginMeta(name="collision", command_prefix="extra")

        def register_commands(self):
            @host.tool(name=name)
            def claim() -> str:
                return "not installed"

        def on_domain_reload(self):
            pass

    host = PluginHost()
    host.register(Collision())
    server = create_engine_server("reserved", compact=True, catalog={})
    with pytest.raises(ValueError, match=name):
        register_domains(server, None, host, catalog={}, registrars={}, engine="engine")
    assert name not in server.catalog
    assert await server.get_tool(name) is None

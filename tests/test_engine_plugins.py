from pathlib import Path
from unittest.mock import Mock

import pytest

from biome_editor.interfaces import IPlugin, PluginMeta
from biome_editor.plugins import CatalogPlugin, PluginConfig, PluginHost, register_domains


def test_config_preserves_sqlite_location_namespaces_types_and_failed_write(tmp_path: Path):
    config = PluginConfig(tmp_path, "one")
    config.set_string("label", "value")
    config.set_bool("flag", True)
    config.set_int("rows", 7)
    config.set_float("ratio", 2.5)
    assert config.database == tmp_path / "local" / "biome-mcp" / "plugins.sqlite3"
    reopened = PluginConfig(tmp_path, "one")
    assert (reopened.get_string("label"), reopened.get_bool("flag"), reopened.get_float("ratio")) == (
        "value", True, 2.5,
    )
    assert PluginConfig(tmp_path, "two").get_int("rows", -1) == -1
    assert reopened.get_int("flag", -2) == -2
    with pytest.raises(TypeError):
        reopened.set_int("rows", False)
    assert reopened.get_int("rows") == 7
    with pytest.raises(ValueError):
        reopened.set_float("ratio", float("nan"))
    assert reopened.get_float("ratio") == 2.5
    reopened.delete("rows")
    assert config.get_int("rows", -3) == -3


def test_host_rolls_back_partial_and_conflicting_registration():
    host = PluginHost()

    def add(registry, bridge):
        registry.tool(name="shared")(lambda: "owner")

    def failing(registry, bridge):
        registry.tool(name="partial")(lambda: None)
        raise ValueError("aborted")

    def conflicting(registry, bridge):
        registry.tool(name="extra")(lambda: None)
        registry.tool(name="shared")(lambda: None)

    catalog = {"shared": {"category": "SCENE"}}
    for name, registrar in [("owner", add), ("broken", failing), ("conflict", conflicting), ("owner", failing)]:
        host.register(CatalogPlugin(name, registrar, None, host, catalog=catalog, engine="Fixture"))

    for _ in range(2):
        host.register_all()
        assert host.commands["shared"][0]() == "owner"
        assert set(host.commands) == {"shared"}
        assert host.get_owned_commands("owner") == ["shared"]
        assert [p.meta.name for p in host.get_all()] == ["owner", "broken", "conflict"]
        assert [name for name, _ in host.get_failed_plugins()] == ["broken", "conflict"]
        assert host.plugins["owner"].get_tool_subcategory("shared") == "SCENE"
        assert host.plugins["conflict"].get_tool_subcategory("shared") is None


def test_register_domains_keeps_extension_and_fails_before_publishing_missing_tools():
    host = PluginHost()

    class Extra(IPlugin):
        meta = PluginMeta(name="external", command_prefix="external")
        reloads = 0

        def register_commands(self):
            @host.tool(name="external_status")
            def status():
                return self.reloads

        def on_domain_reload(self):
            self.reloads += 1

    extra = Extra()
    host.register(extra)
    server = Mock()
    with pytest.raises(RuntimeError, match="missing tools: get_scene_tree"):
        register_domains(server, None, host, catalog={"get_scene_tree": {}}, registrars={}, engine="Fixture")
    server.tool.assert_not_called()

    class EnginePlugin(CatalogPlugin):
        def __init__(self, name, registrar, bridge, host):
            super().__init__(name, registrar, bridge, host, catalog={}, engine="Fixture")

    def register(registry, bridge):
        registry.tool(name="tree")(lambda: None)

    assert register_domains(
        server, None, host, catalog={"tree": {}}, registrars={"scene": register},
        engine="Fixture", plugin_factory=EnginePlugin,
    ) is host
    assert isinstance(host.plugins["scene"], EnginePlugin)
    host.on_domain_reload()
    assert host.get_owned_commands("external") == ["external_status"]
    assert host.commands["external_status"][0]() == 1
    assert server.tool.call_count == 2

"""TDD tests for settings, status_model, and plugin_host modules."""
from __future__ import annotations

import pytest


# ── IEditorSettings ───────────────────────────────────────────────────────────

def test_editor_settings_cannot_instantiate_directly():
    from biome_editor.interfaces.settings import IEditorSettings
    with pytest.raises(TypeError):
        IEditorSettings()


def test_editor_settings_partial_impl_raises():
    from biome_editor.interfaces.settings import IEditorSettings

    class Partial(IEditorSettings):
        def get_port(self) -> int: return 9500
        # rest omitted

    with pytest.raises(TypeError):
        Partial()


def test_editor_settings_full_impl_instantiates():
    from biome_editor.interfaces.settings import IEditorSettings, SecurityLevel, ToolPreset

    class Concrete(IEditorSettings):
        def get_port(self): return 9500
        def set_port(self, port): pass
        def get_security_level(self): return SecurityLevel.AllowAll
        def set_security_level(self, level): pass
        def is_tool_enabled(self, name): return True
        def set_tool_enabled(self, name, enabled): pass
        def get_tool_names(self): return []
        def get_catalog_categories(self): return {}
        def apply_preset(self, preset): pass

    obj = Concrete()
    assert obj.get_port() == 9500
    assert obj.get_security_level() == SecurityLevel.AllowAll


def test_security_level_values():
    from biome_editor.interfaces.settings import SecurityLevel
    assert SecurityLevel.Standard.value == "Standard"
    assert SecurityLevel.AllowAll.value == "AllowAll"
    assert SecurityLevel.Strict.value == "Strict"


def test_tool_preset_values():
    from biome_editor.interfaces.settings import ToolPreset
    assert ToolPreset.Minimal.value == "Minimal"
    assert ToolPreset.Full.value == "Full"
    assert ToolPreset.NoVisuals.value == "NoVisuals"


# ── StatusModel ───────────────────────────────────────────────────────────────

def test_status_model_instantiates():
    from biome_editor.status_model import StatusModel
    assert StatusModel() is not None


def test_get_state_down_when_not_running():
    from biome_editor.status_model import State, StatusModel
    assert StatusModel.get_state(False, False) == State.Down
    assert StatusModel.get_state(False, True) == State.Down


def test_get_state_up_when_running_and_connected():
    from biome_editor.status_model import State, StatusModel
    assert StatusModel.get_state(True, True) == State.Up


def test_get_state_listen_when_running_not_connected():
    from biome_editor.status_model import State, StatusModel
    assert StatusModel.get_state(True, False) == State.Listen


def test_get_state_chat_active():
    from biome_editor.status_model import State, StatusModel
    assert StatusModel.get_state(True, False, is_chat_running=True) == State.ChatActive


def test_get_substate_priority():
    from biome_editor.status_model import SubState, StatusModel
    # bind_failed beats compile_failed
    assert StatusModel.get_substate(True, True, True, True) == SubState.BindFailed
    assert StatusModel.get_substate(False, False, False, True) == SubState.CompileFailed
    assert StatusModel.get_substate(True, False, False, False) == SubState.Compiling
    assert StatusModel.get_substate(False, True, False, False) == SubState.PortMismatch
    assert StatusModel.get_substate(False, False, False, False) == SubState.OK


def test_get_label_state_variants():
    from biome_editor.status_model import State, StatusModel
    assert StatusModel.get_label(State.Up, 9500) == "ONLINE :9500"
    assert StatusModel.get_label(State.Listen, 9500) == "LISTENING"
    assert StatusModel.get_label(State.ChatActive, 9500) == "CHAT MODE"
    assert StatusModel.get_label(State.Down, 9500) == "OFFLINE"


def test_get_label_substate_overrides():
    from biome_editor.status_model import State, SubState, StatusModel
    assert StatusModel.get_label(State.Up, 9500, SubState.BindFailed) == "BIND FAILED"
    assert StatusModel.get_label(State.Up, 9500, SubState.CompileFailed) == "COMPILE ERROR"


def test_get_sub_state_variants():
    from biome_editor.status_model import State, StatusModel
    assert StatusModel.get_sub(State.Up) == "client connected"
    assert StatusModel.get_sub(State.Listen) == "no client"
    assert StatusModel.get_sub(State.ChatActive) == "chat backend active"
    assert StatusModel.get_sub(State.Down) == "server stopped"


def test_get_sub_compiling_with_elapsed():
    from biome_editor.status_model import State, SubState, StatusModel
    assert StatusModel.get_sub(State.Listen, SubState.Compiling, 3.5) == "compiling — 3.5s"
    assert StatusModel.get_sub(State.Listen, SubState.Compiling) == "compiling — clients wait"


def test_get_pill_state_variants():
    from biome_editor.status_model import State, StatusModel
    assert StatusModel.get_pill(State.Up, 9500, "Biome") == "Biome :9500"
    assert StatusModel.get_pill(State.Listen, 9500, "Biome") == "Biome ..."
    assert StatusModel.get_pill(State.ChatActive, 9500, "Biome") == "Biome Chat"
    assert StatusModel.get_pill(State.Down, 9500, "Biome") == "Biome off"


def test_get_pill_error_substate():
    from biome_editor.status_model import State, SubState, StatusModel
    assert StatusModel.get_pill(State.Up, 9500, "Biome", SubState.BindFailed) == "Biome err"
    assert StatusModel.get_pill(State.Up, 9500, "Biome", SubState.CompileFailed) == "Biome err"
    assert StatusModel.get_pill(State.Up, 9500, "Biome", SubState.Compiling) == "Biome ..."


def test_get_css_key():
    from biome_editor.status_model import State, StatusModel
    assert StatusModel.get_css_key(State.Up) == "up"
    assert StatusModel.get_css_key(State.Listen) == "listen"
    assert StatusModel.get_css_key(State.ChatActive) == "chat"
    assert StatusModel.get_css_key(State.Down) == "down"


def test_status_palette_default():
    from biome_editor.status_model import StatusPalette
    p = StatusPalette.default()
    assert p.up.dot == "#44ff44"
    assert p.down.halo == "#00000000"
    assert p.listen.chip_border == "#2a4a6a"
    assert p.chat.text == "#ff88ff"


def test_status_color_fields():
    from biome_editor.status_model import StatusColor
    c = StatusColor(text="#fff", chip_bg="#000", chip_border="#aaa", dot="#f00", halo="#00f")
    assert c.text == "#fff"
    assert c.halo == "#00f"


# ── IPlugin / IPluginHost / IPluginConfig ─────────────────────────────────────

def test_plugin_meta_dataclass():
    from biome_editor.interfaces.plugin_host import PluginMeta
    m = PluginMeta(name="TestPlugin", command_prefix="test")
    assert m.name == "TestPlugin"
    assert m.command_prefix == "test"
    assert m.description == ""
    assert m.has_settings_ui is False
    assert m.additional_commands == []


def test_plugin_config_cannot_instantiate_directly():
    from biome_editor.interfaces.plugin_host import IPluginConfig
    with pytest.raises(TypeError):
        IPluginConfig()


def test_plugin_config_full_impl_instantiates():
    from biome_editor.interfaces.plugin_host import IPluginConfig

    class DictConfig(IPluginConfig):
        def __init__(self): self._store: dict = {}
        def get_string(self, key, default=""): return self._store.get(key, default)
        def set_string(self, key, value): self._store[key] = value
        def get_bool(self, key, default=False): return self._store.get(key, default)
        def set_bool(self, key, value): self._store[key] = value
        def get_int(self, key, default=0): return self._store.get(key, default)
        def set_int(self, key, value): self._store[key] = value
        def get_float(self, key, default=0.0): return self._store.get(key, default)
        def set_float(self, key, value): self._store[key] = value
        def delete(self, key): self._store.pop(key, None)

    cfg = DictConfig()
    cfg.set_string("x", "hello")
    assert cfg.get_string("x") == "hello"
    assert cfg.get_string("missing", "fallback") == "fallback"


def test_plugin_cannot_instantiate_directly():
    from biome_editor.interfaces.plugin_host import IPlugin
    with pytest.raises(TypeError):
        IPlugin()


def test_plugin_partial_impl_raises():
    from biome_editor.interfaces.plugin_host import IPlugin, PluginMeta

    class Partial(IPlugin):
        @property
        def meta(self): return PluginMeta("P", "p")
        # register_commands and on_domain_reload omitted

    with pytest.raises(TypeError):
        Partial()


def test_plugin_full_impl_instantiates():
    from biome_editor.interfaces.plugin_host import IPlugin, PluginMeta

    class Concrete(IPlugin):
        @property
        def meta(self): return PluginMeta("MyPlugin", "my", description="Test plugin")
        def register_commands(self): pass
        def on_domain_reload(self): pass

    p = Concrete()
    assert p.meta.name == "MyPlugin"
    assert p.get_tool_subcategory("my_cmd") is None
    assert p.build_settings_ui() is None


def test_plugin_host_cannot_instantiate_directly():
    from biome_editor.interfaces.plugin_host import IPluginHost
    with pytest.raises(TypeError):
        IPluginHost()


def test_plugin_host_full_impl_instantiates():
    from biome_editor.interfaces.plugin_host import IPlugin, IPluginHost, PluginMeta

    class StubPlugin(IPlugin):
        @property
        def meta(self): return PluginMeta("stub", "stub")
        def register_commands(self): pass
        def on_domain_reload(self): pass

    class MemoryHost(IPluginHost):
        def __init__(self): self._plugins: list = []
        def register(self, plugin): self._plugins.append(plugin)
        def register_all(self):
            for p in self._plugins:
                p.register_commands()
        def on_domain_reload(self):
            for p in self._plugins:
                p.on_domain_reload()
        def get_owned_commands(self, name): return []
        def get_failed_plugins(self): return []
        def get_all(self): return list(self._plugins)

    host = MemoryHost()
    plug = StubPlugin()
    host.register(plug)
    assert len(host.get_all()) == 1
    assert host.get_failed_plugins() == []


# ── Top-level re-exports ──────────────────────────────────────────────────────

def test_top_level_exports_new_symbols():
    import biome_editor
    for name in [
        "IEditorSettings", "SecurityLevel", "ToolPreset",
        "IPlugin", "IPluginConfig", "IPluginHost", "PluginMeta",
        "State", "SubState", "StatusColor", "StatusPalette", "StatusModel",
    ]:
        assert hasattr(biome_editor, name), f"biome_editor missing: {name}"

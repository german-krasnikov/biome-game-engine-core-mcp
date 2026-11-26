"""TDD tests for biome_editor ABC interfaces.

Red phase: written before implementation exists.
"""
from __future__ import annotations

import pytest


# --- IEditorBridge ---

def test_editor_bridge_cannot_instantiate_directly():
    from biome_editor.interfaces.editor_bridge import IEditorBridge
    with pytest.raises(TypeError):
        IEditorBridge()


def test_editor_bridge_partial_impl_raises():
    from biome_editor.interfaces.editor_bridge import IEditorBridge

    class Partial(IEditorBridge):
        @property
        def connected(self) -> bool:
            return False

    with pytest.raises(TypeError):
        Partial()


def test_editor_bridge_full_impl_instantiates():
    from biome_editor.interfaces.editor_bridge import IEditorBridge

    class Concrete(IEditorBridge):
        async def connect(self) -> None: ...
        async def disconnect(self) -> None: ...
        async def send(self, cmd, args, timeout=30.0): return {}
        @property
        def connected(self) -> bool: return False
        @property
        def status(self) -> str: return "ok"
        @property
        def transport_status(self) -> str: return "connected"

    obj = Concrete()
    assert obj is not None


def test_editor_bridge_missing_transport_status_raises():
    from biome_editor.interfaces.editor_bridge import IEditorBridge

    class Partial(IEditorBridge):
        async def connect(self) -> None: ...
        async def disconnect(self) -> None: ...
        async def send(self, cmd, args, timeout=30.0): return {}
        @property
        def connected(self) -> bool: return False
        @property
        def status(self) -> str: return "ok"
        # transport_status intentionally omitted

    with pytest.raises(TypeError):
        Partial()


# --- ISceneGraph ---

def test_scene_graph_cannot_instantiate_directly():
    from biome_editor.interfaces.scene_graph import ISceneGraph
    with pytest.raises(TypeError):
        ISceneGraph()


def test_scene_graph_partial_impl_raises():
    from biome_editor.interfaces.scene_graph import ISceneGraph

    class Partial(ISceneGraph):
        async def get_tree(self, depth=-1): return {}
        # find_nodes, create_node, delete_node omitted

    with pytest.raises(TypeError):
        Partial()


def test_scene_graph_full_impl_instantiates():
    from biome_editor.interfaces.scene_graph import ISceneGraph

    class Concrete(ISceneGraph):
        async def get_tree(self, depth=-1): return {}
        async def find_nodes(self, pattern): return []
        async def create_node(self, node_type, name, parent_path): return {}
        async def delete_node(self, path): return {}
        async def instance_scene(self, path, parent_path): return {}
        async def open_scene(self, path): return {}
        async def save_scene(self, path=None): return {}

    assert Concrete() is not None


# --- IPropertySystem ---

def test_property_system_cannot_instantiate_directly():
    from biome_editor.interfaces.properties import IPropertySystem
    with pytest.raises(TypeError):
        IPropertySystem()


def test_property_system_partial_impl_raises():
    from biome_editor.interfaces.properties import IPropertySystem

    class Partial(IPropertySystem):
        async def get_properties(self, node_path): return {}
        # set_property omitted

    with pytest.raises(TypeError):
        Partial()


def test_property_system_full_impl_instantiates():
    from biome_editor.interfaces.properties import IPropertySystem

    class Concrete(IPropertySystem):
        async def get_properties(self, node_path): return {}
        async def set_property(self, node_path, prop, value): return {}

    assert Concrete() is not None


# --- IAssetManager ---

def test_asset_manager_cannot_instantiate_directly():
    from biome_editor.interfaces.assets import IAssetManager
    with pytest.raises(TypeError):
        IAssetManager()


def test_asset_manager_partial_impl_raises():
    from biome_editor.interfaces.assets import IAssetManager

    class Partial(IAssetManager):
        async def list_assets(self, path, filter_pattern=None): return []
        # get_asset_info omitted

    with pytest.raises(TypeError):
        Partial()


def test_asset_manager_full_impl_instantiates():
    from biome_editor.interfaces.assets import IAssetManager

    class Concrete(IAssetManager):
        async def list_assets(self, path, filter_pattern=None): return []
        async def get_asset_info(self, path): return {}

    assert Concrete() is not None


# --- IConsoleLog ---

def test_console_log_cannot_instantiate_directly():
    from biome_editor.interfaces.console import IConsoleLog
    with pytest.raises(TypeError):
        IConsoleLog()


def test_console_log_partial_impl_raises():
    from biome_editor.interfaces.console import IConsoleLog

    class Partial(IConsoleLog):
        async def get_logs(self, count=50, level="all"): return []
        # mark, get_since omitted

    with pytest.raises(TypeError):
        Partial()


def test_console_log_full_impl_instantiates():
    from biome_editor.interfaces.console import IConsoleLog

    class Concrete(IConsoleLog):
        async def get_logs(self, count=50, level="all"): return []
        async def mark(self): return "id"
        async def get_since(self, mark_id): return []

    assert Concrete() is not None


# --- IViewportCapture ---

def test_viewport_capture_cannot_instantiate_directly():
    from biome_editor.interfaces.viewport import IViewportCapture
    with pytest.raises(TypeError):
        IViewportCapture()


def test_viewport_capture_partial_impl_raises():
    from biome_editor.interfaces.viewport import IViewportCapture

    class Partial(IViewportCapture):
        pass  # screenshot omitted

    with pytest.raises(TypeError):
        Partial()


def test_viewport_capture_full_impl_instantiates():
    from biome_editor.interfaces.viewport import IViewportCapture

    class Concrete(IViewportCapture):
        async def screenshot(self, camera="scene"): return b""
        async def screenshot_game(self, camera=None): return b""

    assert Concrete() is not None


# --- ICompileSystem ---

def test_compile_system_cannot_instantiate_directly():
    from biome_editor.interfaces.compilation import ICompileSystem
    with pytest.raises(TypeError):
        ICompileSystem()


def test_compile_system_partial_impl_raises():
    from biome_editor.interfaces.compilation import ICompileSystem

    class Partial(ICompileSystem):
        async def get_errors(self): return []
        @property
        def is_compiling(self): return False
        # sync omitted

    with pytest.raises(TypeError):
        Partial()


def test_compile_system_full_impl_instantiates():
    from biome_editor.interfaces.compilation import ICompileSystem

    class Concrete(ICompileSystem):
        async def get_errors(self): return []
        @property
        def is_compiling(self): return False
        async def sync(self, timeout=60.0): ...

    assert Concrete() is not None


# --- IPlayMode ---

def test_playmode_cannot_instantiate_directly():
    from biome_editor.interfaces.playmode import IPlayMode
    with pytest.raises(TypeError):
        IPlayMode()


def test_playmode_partial_impl_raises():
    from biome_editor.interfaces.playmode import IPlayMode

    class Partial(IPlayMode):
        async def enter(self): return {}
        # exit, is_playing omitted

    with pytest.raises(TypeError):
        Partial()


def test_playmode_full_impl_instantiates():
    from biome_editor.interfaces.playmode import IPlayMode

    class Concrete(IPlayMode):
        async def enter(self): return {}
        async def exit(self): return {}
        @property
        def is_playing(self): return False
        async def get_state(self): return "stopped"

    assert Concrete() is not None


# --- Top-level import ---

def test_import_biome_editor_no_external_deps():
    """biome_editor imports without any third-party packages installed."""
    import biome_editor
    assert hasattr(biome_editor, "__version__")


def test_top_level_re_exports_all_interfaces():
    import biome_editor
    for name in [
        "IEditorBridge", "ISceneGraph", "IPropertySystem",
        "IAssetManager", "IConsoleLog", "IViewportCapture",
        "ICompileSystem", "IPlayMode", "EditorUnavailableError",
    ]:
        assert hasattr(biome_editor, name), f"biome_editor missing: {name}"


# --- Errors ---

def test_editor_unavailable_is_connection_error():
    from biome_editor.errors import EditorUnavailableError
    err = EditorUnavailableError("gone")
    assert isinstance(err, ConnectionError)


def test_command_timeout_is_editor_unavailable():
    from biome_editor.errors import CommandTimeoutError, EditorUnavailableError
    err = CommandTimeoutError("timed out")
    assert isinstance(err, EditorUnavailableError)
    assert isinstance(err, ConnectionError)


def test_protocol_error_is_exception():
    from biome_editor.errors import ProtocolError
    err = ProtocolError("bad frame")
    assert isinstance(err, Exception)


def test_errors_exported_from_top_level():
    import biome_editor
    assert hasattr(biome_editor, "CommandTimeoutError")
    assert hasattr(biome_editor, "ProtocolError")


# --- ISceneGraph extensions ---

def test_scene_graph_missing_instance_scene_raises():
    from biome_editor.interfaces.scene_graph import ISceneGraph

    class Partial(ISceneGraph):
        async def get_tree(self, depth=-1): return {}
        async def find_nodes(self, pattern): return []
        async def create_node(self, node_type, name, parent_path): return {}
        async def delete_node(self, path): return {}
        async def open_scene(self, path): return {}
        async def save_scene(self, path=None): return {}
        # instance_scene omitted

    with pytest.raises(TypeError):
        Partial()


def test_scene_graph_full_impl_with_extensions_instantiates():
    from biome_editor.interfaces.scene_graph import ISceneGraph

    class Concrete(ISceneGraph):
        async def get_tree(self, depth=-1): return {}
        async def find_nodes(self, pattern): return []
        async def create_node(self, node_type, name, parent_path): return {}
        async def delete_node(self, path): return {}
        async def instance_scene(self, path, parent_path): return {}
        async def open_scene(self, path): return {}
        async def save_scene(self, path=None): return {}

    assert Concrete() is not None


# --- IPlayMode extensions ---

def test_playmode_missing_get_state_raises():
    from biome_editor.interfaces.playmode import IPlayMode

    class Partial(IPlayMode):
        async def enter(self): return {}
        async def exit(self): return {}
        @property
        def is_playing(self): return False
        # get_state omitted

    with pytest.raises(TypeError):
        Partial()


def test_playmode_full_impl_with_get_state_instantiates():
    from biome_editor.interfaces.playmode import IPlayMode

    class Concrete(IPlayMode):
        async def enter(self): return {}
        async def exit(self): return {}
        @property
        def is_playing(self): return False
        async def get_state(self): return "stopped"

    assert Concrete() is not None


# --- IViewportCapture extensions ---

def test_viewport_missing_screenshot_game_raises():
    from biome_editor.interfaces.viewport import IViewportCapture

    class Partial(IViewportCapture):
        async def screenshot(self, camera="scene"): return b""
        # screenshot_game omitted

    with pytest.raises(TypeError):
        Partial()


def test_viewport_full_impl_with_screenshot_game_instantiates():
    from biome_editor.interfaces.viewport import IViewportCapture

    class Concrete(IViewportCapture):
        async def screenshot(self, camera="scene"): return b""
        async def screenshot_game(self, camera=None): return b""

    assert Concrete() is not None


# --- ISignalSystem ---

def test_signal_system_cannot_instantiate_directly():
    from biome_editor.interfaces.signals import ISignalSystem
    with pytest.raises(TypeError):
        ISignalSystem()


def test_signal_system_partial_impl_raises():
    from biome_editor.interfaces.signals import ISignalSystem

    class Partial(ISignalSystem):
        async def list_signals(self, node_path): return []
        # connect_signal, disconnect_signal, get_connections omitted

    with pytest.raises(TypeError):
        Partial()


def test_signal_system_full_impl_instantiates():
    from biome_editor.interfaces.signals import ISignalSystem

    class Concrete(ISignalSystem):
        async def list_signals(self, node_path): return []
        async def connect_signal(self, source, signal, target, method): return {}
        async def disconnect_signal(self, source, signal, target, method): return {}
        async def get_connections(self, node_path, signal): return []

    assert Concrete() is not None


# --- INodeOps ---

def test_node_ops_cannot_instantiate_directly():
    from biome_editor.interfaces.node_ops import INodeOps
    with pytest.raises(TypeError):
        INodeOps()


def test_node_ops_partial_impl_raises():
    from biome_editor.interfaces.node_ops import INodeOps

    class Partial(INodeOps):
        async def rename(self, path, new_name): return {}
        # reparent, duplicate, describe, call_method omitted

    with pytest.raises(TypeError):
        Partial()


def test_node_ops_full_impl_instantiates():
    from biome_editor.interfaces.node_ops import INodeOps

    class Concrete(INodeOps):
        async def rename(self, path, new_name): return {}
        async def reparent(self, path, new_parent): return {}
        async def duplicate(self, path, new_name=None): return {}
        async def describe(self, path): return {}
        async def call_method(self, path, method, args=None): return {}

    assert Concrete() is not None


# --- IFilesystem ---

def test_filesystem_cannot_instantiate_directly():
    from biome_editor.interfaces.filesystem import IFilesystem
    with pytest.raises(TypeError):
        IFilesystem()


def test_filesystem_partial_impl_raises():
    from biome_editor.interfaces.filesystem import IFilesystem

    class Partial(IFilesystem):
        async def read_file(self, path): return ""
        async def list_dir(self, path): return []
        # write_file, search_files omitted

    with pytest.raises(TypeError):
        Partial()


def test_filesystem_full_impl_instantiates():
    from biome_editor.interfaces.filesystem import IFilesystem

    class Concrete(IFilesystem):
        async def read_file(self, path): return ""
        async def write_file(self, path, content): return {}
        async def list_dir(self, path): return []
        async def search_files(self, pattern, in_path=None): return []

    assert Concrete() is not None


# --- IProjectSettings ---

def test_project_settings_cannot_instantiate_directly():
    from biome_editor.interfaces.project_settings import IProjectSettings
    with pytest.raises(TypeError):
        IProjectSettings()


def test_project_settings_partial_impl_raises():
    from biome_editor.interfaces.project_settings import IProjectSettings

    class Partial(IProjectSettings):
        async def get_setting(self, key, default=None): return None
        # set_setting omitted

    with pytest.raises(TypeError):
        Partial()


def test_project_settings_full_impl_instantiates():
    from biome_editor.interfaces.project_settings import IProjectSettings

    class Concrete(IProjectSettings):
        async def get_setting(self, key, default=None): return None
        async def set_setting(self, key, value): return {}

    assert Concrete() is not None


# --- IEditorOps ---

def test_editor_ops_cannot_instantiate_directly():
    from biome_editor.interfaces.editor_ops import IEditorOps
    with pytest.raises(TypeError):
        IEditorOps()


def test_editor_ops_partial_impl_raises():
    from biome_editor.interfaces.editor_ops import IEditorOps

    class Partial(IEditorOps):
        async def undo(self): return {}
        async def get_selection(self): return []
        # select_node, describe_class omitted

    with pytest.raises(TypeError):
        Partial()


def test_editor_ops_full_impl_instantiates():
    from biome_editor.interfaces.editor_ops import IEditorOps

    class Concrete(IEditorOps):
        async def undo(self): return {}
        async def get_selection(self): return []
        async def select_node(self, path): return {}
        async def describe_class(self, class_name): return {}

    assert Concrete() is not None


# --- ITransformSystem ---

def test_transform_system_cannot_instantiate_directly():
    from biome_editor.interfaces.transform import ITransformSystem
    with pytest.raises(TypeError):
        ITransformSystem()


def test_transform_system_partial_impl_raises():
    from biome_editor.interfaces.transform import ITransformSystem

    class Partial(ITransformSystem):
        async def set_transform(self, path, position=None, rotation=None, scale=None): return {}
        # get_spatial_context omitted

    with pytest.raises(TypeError):
        Partial()


def test_transform_system_full_impl_instantiates():
    from biome_editor.interfaces.transform import ITransformSystem

    class Concrete(ITransformSystem):
        async def set_transform(self, path, position=None, rotation=None, scale=None): return {}
        async def get_spatial_context(self, path): return {}

    assert Concrete() is not None


# --- Updated top-level re-exports (all 14 interfaces) ---

def test_top_level_re_exports_all_new_interfaces():
    import biome_editor
    new_names = [
        "ISignalSystem", "INodeOps", "IFilesystem",
        "IProjectSettings", "IEditorOps", "ITransformSystem",
    ]
    for name in new_names:
        assert hasattr(biome_editor, name), f"biome_editor missing: {name}"

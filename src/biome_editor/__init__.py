from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

from .errors import CommandTimeoutError, EditorUnavailableError, ProtocolError
from .interfaces import (
    IAssetManager,
    ICompileSystem,
    IConsoleLog,
    IEditorBridge,
    IEditorOps,
    IEditorSettings,
    IFilesystem,
    INodeOps,
    IPlayMode,
    IPlugin,
    IPluginConfig,
    IPluginHost,
    IProjectSettings,
    IPropertySystem,
    ISceneGraph,
    ISignalSystem,
    ITransformSystem,
    IViewportCapture,
    PluginMeta,
    SecurityLevel,
    ToolPreset,
    IMaterialSystem,
    MaterialPropertyType,
    MaterialPropertyInfo,
    IAnimationSystem,
    IVFXSystem,
    ITimelineSystem,
)
from .status_model import State, StatusColor, StatusModel, StatusPalette, SubState
from .port_resolver import (
    resolve_port, is_valid_port, is_same_port_attempt,
    backoff_delay_ms, find_free_port,
)
from .tool_schema import ArgSchema, ToolEffect, ToolSchema
from .sync_protocol import (
    SyncState, SyncStatus, parse_sync_ack,
    should_wait_for_reconnect, is_terminal,
)

try:
    __version__ = version("biome-editor-core")
except PackageNotFoundError:
    __version__ = "0.0.0"

__all__ = [
    "__version__",
    "IEditorBridge",
    "ISceneGraph",
    "IPropertySystem",
    "IAssetManager",
    "IConsoleLog",
    "IViewportCapture",
    "ICompileSystem",
    "IPlayMode",
    "ISignalSystem",
    "INodeOps",
    "IFilesystem",
    "IProjectSettings",
    "IEditorOps",
    "ITransformSystem",
    "IEditorSettings",
    "SecurityLevel",
    "ToolPreset",
    "IPlugin",
    "IPluginConfig",
    "IPluginHost",
    "PluginMeta",
    "State",
    "SubState",
    "StatusColor",
    "StatusPalette",
    "StatusModel",
    "EditorUnavailableError",
    "CommandTimeoutError",
    "ProtocolError",
    "resolve_port",
    "is_valid_port",
    "is_same_port_attempt",
    "backoff_delay_ms",
    "find_free_port",
    "ToolSchema",
    "ArgSchema",
    "ToolEffect",
    "SyncState",
    "SyncStatus",
    "parse_sync_ack",
    "should_wait_for_reconnect",
    "is_terminal",
    "IMaterialSystem",
    "MaterialPropertyType",
    "MaterialPropertyInfo",
    "IAnimationSystem",
    "IVFXSystem",
    "ITimelineSystem",
]

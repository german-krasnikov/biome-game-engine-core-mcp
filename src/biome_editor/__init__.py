from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

from .errors import CommandTimeoutError, EditorUnavailableError, ProtocolError
from .interfaces import (
    IAssetManager,
    ICompileSystem,
    IConsoleLog,
    IEditorBridge,
    IEditorOps,
    IFilesystem,
    INodeOps,
    IPlayMode,
    IProjectSettings,
    IPropertySystem,
    ISceneGraph,
    ISignalSystem,
    ITransformSystem,
    IViewportCapture,
)
from .tool_schema import ArgSchema, ToolEffect, ToolSchema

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
    "EditorUnavailableError",
    "CommandTimeoutError",
    "ProtocolError",
    "ToolSchema",
    "ArgSchema",
    "ToolEffect",
]

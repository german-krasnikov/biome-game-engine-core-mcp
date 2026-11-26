from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum

__all__ = ["SecurityLevel", "ToolPreset", "IEditorSettings"]


class SecurityLevel(Enum):
    Standard = "Standard"
    AllowAll = "AllowAll"
    Strict = "Strict"


class ToolPreset(Enum):
    Minimal = "Minimal"
    Full = "Full"
    NoVisuals = "NoVisuals"


class IEditorSettings(ABC):
    """Engine-agnostic persistent settings for the MCP plugin.

    Implementations back this with EditorPrefs (Unity), EditorSettings (Godot), etc.
    """

    # ── Port ──────────────────────────────────────────────────────────────────

    @abstractmethod
    def get_port(self) -> int: ...

    @abstractmethod
    def set_port(self, port: int) -> None: ...

    # ── Security ──────────────────────────────────────────────────────────────

    @abstractmethod
    def get_security_level(self) -> SecurityLevel: ...

    @abstractmethod
    def set_security_level(self, level: SecurityLevel) -> None: ...

    # ── Tools ─────────────────────────────────────────────────────────────────

    @abstractmethod
    def is_tool_enabled(self, tool_name: str) -> bool: ...

    @abstractmethod
    def set_tool_enabled(self, tool_name: str, enabled: bool) -> None: ...

    @abstractmethod
    def get_tool_names(self) -> list[str]: ...

    # ── Catalog ───────────────────────────────────────────────────────────────

    @abstractmethod
    def get_catalog_categories(self) -> dict[str, list[str]]: ...

    # ── Presets ───────────────────────────────────────────────────────────────

    @abstractmethod
    def apply_preset(self, preset: ToolPreset) -> None: ...

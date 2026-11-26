from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

__all__ = ["PluginMeta", "IPluginConfig", "IPlugin", "IPluginHost"]


@dataclass
class PluginMeta:
    name: str
    command_prefix: str
    description: str = ""
    has_settings_ui: bool = False
    additional_commands: list[str] = field(default_factory=list)


class IPluginConfig(ABC):
    """Namespaced key-value storage for one plugin. Engine-backed (EditorPrefs, file, etc.)."""

    @abstractmethod
    def get_string(self, key: str, default: str = "") -> str: ...

    @abstractmethod
    def set_string(self, key: str, value: str) -> None: ...

    @abstractmethod
    def get_bool(self, key: str, default: bool = False) -> bool: ...

    @abstractmethod
    def set_bool(self, key: str, value: bool) -> None: ...

    @abstractmethod
    def get_int(self, key: str, default: int = 0) -> int: ...

    @abstractmethod
    def set_int(self, key: str, value: int) -> None: ...

    @abstractmethod
    def get_float(self, key: str, default: float = 0.0) -> float: ...

    @abstractmethod
    def set_float(self, key: str, value: float) -> None: ...

    @abstractmethod
    def delete(self, key: str) -> None: ...


class IPlugin(ABC):
    """ABC for a plugin that extends the host editor plugin's command set."""

    @property
    @abstractmethod
    def meta(self) -> PluginMeta: ...

    @abstractmethod
    def register_commands(self) -> None:
        """Register this plugin's commands with the host command router."""

    @abstractmethod
    def on_domain_reload(self) -> None:
        """Called after engine domain/script reload. Re-register state if needed."""

    def get_tool_subcategory(self, command: str) -> str | None:
        """Optional subcategory for the command in the UI. None falls back to plugin name."""
        return None

    def build_settings_ui(self) -> object | None:
        """Return engine-specific UI widget or None. Caller casts to concrete type."""
        return None


class IPluginHost(ABC):
    """Engine-agnostic plugin registry host."""

    @abstractmethod
    def register(self, plugin: IPlugin) -> None:
        """Register a plugin. Duplicate name logs an error and refuses the second registration."""

    @abstractmethod
    def register_all(self) -> None:
        """Call register_commands() on each plugin with snapshot/rollback on failure."""

    @abstractmethod
    def on_domain_reload(self) -> None:
        """Forward domain-reload signal to every registered plugin."""

    @abstractmethod
    def get_owned_commands(self, plugin_name: str) -> list[str]:
        """Commands whose registration owner == plugin_name (exact attribution, not prefix guess)."""

    @abstractmethod
    def get_failed_plugins(self) -> list[tuple[str, str]]:
        """[(name, error_message)] for plugins whose register_commands() raised."""

    @abstractmethod
    def get_all(self) -> list[IPlugin]:
        """All registered plugin instances in registration order."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

__all__ = ["IEditorBridge"]


class IEditorBridge(ABC):
    """Transport contract between Python MCP server and an editor plugin."""

    @abstractmethod
    async def connect(self) -> None:
        """Open TCP connection to the editor. Raises ConnectionError on failure."""

    @abstractmethod
    async def disconnect(self) -> None:
        """Close TCP connection. Idempotent."""

    @abstractmethod
    async def send(self, cmd: str, args: dict[str, Any], timeout: float = 30.0) -> dict:
        """Send a command and await its response dict. Raises ConnectionError."""

    @property
    @abstractmethod
    def connected(self) -> bool:
        """True when the TCP socket is open and usable."""

    @property
    @abstractmethod
    def status(self) -> str:
        """Human-readable connection status string."""

    @property
    @abstractmethod
    def transport_status(self) -> str:
        """Low-level transport state (e.g. 'connected', 'disconnected', 'error')."""

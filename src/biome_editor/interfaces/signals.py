from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["ISignalSystem"]


class ISignalSystem(ABC):
    """Signal/event wiring contract."""

    @abstractmethod
    async def list_signals(self, node_path: str) -> list[dict]: ...

    @abstractmethod
    async def connect_signal(
        self, source: str, signal: str, target: str, method: str
    ) -> dict: ...

    @abstractmethod
    async def disconnect_signal(
        self, source: str, signal: str, target: str, method: str
    ) -> dict: ...

    @abstractmethod
    async def get_connections(self, node_path: str, signal: str) -> list[dict]: ...

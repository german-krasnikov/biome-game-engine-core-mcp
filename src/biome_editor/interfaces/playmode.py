from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IPlayMode"]


class IPlayMode(ABC):
    """Play mode lifecycle contract."""

    @abstractmethod
    async def enter(self) -> dict: ...

    @abstractmethod
    async def exit(self) -> dict: ...

    @property
    @abstractmethod
    def is_playing(self) -> bool: ...

    @abstractmethod
    async def get_state(self) -> str:
        """Return 'stopped', 'playing', or 'paused'."""

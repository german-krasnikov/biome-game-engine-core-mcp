from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IViewportCapture"]


class IViewportCapture(ABC):
    """Editor viewport screenshot contract."""

    @abstractmethod
    async def screenshot(self, camera: str = "scene") -> bytes:
        """Return raw PNG bytes from the editor viewport."""

    @abstractmethod
    async def screenshot_game(self, camera: str | None = None) -> bytes:
        """Return raw PNG bytes from the game/play viewport."""

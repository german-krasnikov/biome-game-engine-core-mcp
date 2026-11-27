"""Animation system contract — experimental (C0: 0 consumers, KPI: multi-engine roadmap)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

__all__ = ["IAnimationSystem"]


class IAnimationSystem(ABC):
    """Animation listing, playback, and property mutation contract."""

    @abstractmethod
    async def list_animations(self, object_path: str) -> list[str]: ...

    @abstractmethod
    async def get_animation(self, object_path: str, name: str) -> dict: ...

    @abstractmethod
    async def play_animation(self, object_path: str, name: str, speed: float = 1.0) -> dict: ...

    @abstractmethod
    async def stop_animation(self, object_path: str) -> dict: ...

    @abstractmethod
    async def set_animation_property(
        self, object_path: str, name: str, prop: str, value: Any
    ) -> dict: ...

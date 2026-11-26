from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

__all__ = ["ITransformSystem"]


class ITransformSystem(ABC):
    """Spatial transform read/write contract."""

    @abstractmethod
    async def set_transform(
        self,
        path: str,
        position: list[float] | None = None,
        rotation: list[float] | None = None,
        scale: list[float] | None = None,
    ) -> dict: ...

    @abstractmethod
    async def get_spatial_context(self, path: str) -> dict: ...

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

__all__ = ["IPropertySystem"]


class IPropertySystem(ABC):
    """Node property read/write contract."""

    @abstractmethod
    async def get_properties(self, node_path: str) -> dict: ...

    @abstractmethod
    async def set_property(self, node_path: str, property: str, value: Any) -> dict: ...

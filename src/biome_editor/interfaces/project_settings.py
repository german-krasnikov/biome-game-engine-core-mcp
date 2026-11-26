from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

__all__ = ["IProjectSettings"]


class IProjectSettings(ABC):
    """Project-level configuration read/write contract."""

    @abstractmethod
    async def get_setting(self, key: str, default: Any = None) -> Any: ...

    @abstractmethod
    async def set_setting(self, key: str, value: Any) -> dict: ...

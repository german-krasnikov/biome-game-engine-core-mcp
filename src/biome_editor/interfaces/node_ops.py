from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

__all__ = ["INodeOps"]


class INodeOps(ABC):
    """Node mutation operations beyond create/delete."""

    @abstractmethod
    async def rename(self, path: str, new_name: str) -> dict: ...

    @abstractmethod
    async def reparent(self, path: str, new_parent: str) -> dict: ...

    @abstractmethod
    async def duplicate(self, path: str, new_name: str | None = None) -> dict: ...

    @abstractmethod
    async def describe(self, path: str) -> dict: ...

    @abstractmethod
    async def call_method(
        self, path: str, method: str, args: list[Any] | None = None
    ) -> dict: ...

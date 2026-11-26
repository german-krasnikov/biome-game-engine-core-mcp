from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IEditorOps"]


class IEditorOps(ABC):
    """Editor-level operations: undo, selection, class introspection."""

    @abstractmethod
    async def undo(self) -> dict: ...

    @abstractmethod
    async def get_selection(self) -> list[str]: ...

    @abstractmethod
    async def select_node(self, path: str) -> dict: ...

    @abstractmethod
    async def describe_class(self, class_name: str) -> dict: ...

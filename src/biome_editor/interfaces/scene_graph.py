from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["ISceneGraph"]


class ISceneGraph(ABC):
    """Scene tree navigation and mutation contract."""

    @abstractmethod
    async def get_tree(self, depth: int = -1) -> dict: ...

    @abstractmethod
    async def find_nodes(self, pattern: str) -> list[dict]: ...

    @abstractmethod
    async def create_node(self, node_type: str, name: str, parent_path: str) -> dict: ...

    @abstractmethod
    async def delete_node(self, path: str) -> dict: ...

    @abstractmethod
    async def instance_scene(self, path: str, parent_path: str) -> dict: ...

    @abstractmethod
    async def open_scene(self, path: str) -> dict: ...

    @abstractmethod
    async def save_scene(self, path: str | None = None) -> dict: ...

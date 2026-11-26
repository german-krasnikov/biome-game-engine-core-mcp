from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IFilesystem"]


class IFilesystem(ABC):
    """Project filesystem read/write contract."""

    @abstractmethod
    async def read_file(self, path: str) -> str: ...

    @abstractmethod
    async def write_file(self, path: str, content: str) -> dict: ...

    @abstractmethod
    async def list_dir(self, path: str) -> list[dict]: ...

    @abstractmethod
    async def search_files(
        self, pattern: str, in_path: str | None = None
    ) -> list[str]: ...

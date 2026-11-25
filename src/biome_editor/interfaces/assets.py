from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IAssetManager"]


class IAssetManager(ABC):
    """Asset listing and introspection contract."""

    @abstractmethod
    async def list_assets(self, path: str, filter_pattern: str | None = None) -> list[dict]: ...

    @abstractmethod
    async def get_asset_info(self, path: str) -> dict: ...

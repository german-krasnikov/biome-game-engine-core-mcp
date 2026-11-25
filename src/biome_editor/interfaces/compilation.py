from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["ICompileSystem"]


class ICompileSystem(ABC):
    """Script compilation state contract."""

    @abstractmethod
    async def get_errors(self) -> list[dict]: ...

    @property
    @abstractmethod
    def is_compiling(self) -> bool: ...

    @abstractmethod
    async def sync(self, timeout: float = 60.0) -> None:
        """Trigger recompilation and wait. Raises TimeoutError."""

from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IBatchSystem"]


class IBatchSystem(ABC):
    """Atomic batch execution contract."""

    @abstractmethod
    async def execute_batch(self, commands: list[dict]) -> dict:
        """Execute multiple commands in a single transaction."""

from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IVerifySystem"]


class IVerifySystem(ABC):
    """Scene verification and validation contract."""

    @abstractmethod
    async def validate_references(self) -> dict:
        """Check all asset references in the current scene for broken refs."""

    @abstractmethod
    async def scan_scene(self) -> dict:
        """Scan the current scene for common issues."""

    @abstractmethod
    async def verify_after_change(self) -> dict:
        """Post-mutation verification: compile status + reference check."""

from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IVerifySystem"]


class IVerifySystem(ABC):
    """Scene verification and validation contract.

    validate_references MUST count missing references in the error total.
    A summary like ``"0 errors"`` with unreported MISSING refs is a contract
    violation — MISSING refs are errors.
    """

    @abstractmethod
    async def validate_references(self) -> dict:
        """Check all asset references in the current scene for broken refs.

        Return dict must include ``errors`` count that includes missing refs.
        """

    @abstractmethod
    async def scan_scene(self) -> dict:
        """Scan the current scene for common issues."""

    @abstractmethod
    async def verify_after_change(self) -> dict:
        """Post-mutation verification: compile status + reference check."""

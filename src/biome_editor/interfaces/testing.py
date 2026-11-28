from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["ITestingSystem"]


class ITestingSystem(ABC):
    """Editor test runner contract."""

    @abstractmethod
    async def run_tests(self, filter: str = "", mode: str = "editor") -> dict:
        """Start a test run with optional filter and mode."""

    @abstractmethod
    async def get_test_run(self, run_id: str) -> dict:
        """Get results of a test run by run_id."""

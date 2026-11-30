from __future__ import annotations

from abc import ABC, abstractmethod

__all__ = ["IConsoleLog", "CONSOLE_NO_ENTRIES", "CONSOLE_NO_ENTRIES_SINCE"]

CONSOLE_NO_ENTRIES = "(no console entries)"
CONSOLE_NO_ENTRIES_SINCE = "(no entries since mark)"


class IConsoleLog(ABC):
    """Editor console log access contract.

    Sentinel constants: implementations MUST return ``CONSOLE_NO_ENTRIES``
    (not empty string) when no log entries are available, and
    ``CONSOLE_NO_ENTRIES_SINCE`` when get_since finds no new entries.
    """

    @abstractmethod
    async def get_logs(self, count: int = 50, level: str = "all") -> list[dict]: ...

    @abstractmethod
    async def mark(self) -> str:
        """Return a mark ID for get_since filtering."""

    @abstractmethod
    async def get_since(self, mark_id: str) -> list[dict]: ...

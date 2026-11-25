from __future__ import annotations

__all__ = ["EditorUnavailableError"]


class EditorUnavailableError(ConnectionError):
    """Engine editor is not reachable."""

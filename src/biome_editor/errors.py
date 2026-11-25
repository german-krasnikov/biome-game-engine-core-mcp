from __future__ import annotations

__all__ = ["EditorUnavailableError", "CommandTimeoutError", "ProtocolError"]


class EditorUnavailableError(ConnectionError):
    """Engine editor is not reachable."""


class CommandTimeoutError(EditorUnavailableError):
    """Command was sent but no response arrived within the timeout."""


class ProtocolError(Exception):
    """TCP framing or protocol version mismatch."""

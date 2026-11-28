from __future__ import annotations

# P13-NOTE: KPI justification — standard error hierarchy for all engine bridges.
# Consumers: UE bridge (via IEditorBridge contract), Godot bridge (pending).
# Unity has local errors.py with engine-specific extras; base classes should migrate here.
__all__ = ["EditorUnavailableError", "CommandTimeoutError", "ProtocolError"]


class EditorUnavailableError(ConnectionError):
    """Engine editor is not reachable."""


class CommandTimeoutError(EditorUnavailableError):
    """Command was sent but no response arrived within the timeout."""


class ProtocolError(Exception):
    """TCP framing or protocol version mismatch."""

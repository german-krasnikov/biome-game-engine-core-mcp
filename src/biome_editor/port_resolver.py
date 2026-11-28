"""Pure port resolution and bind-retry strategy — zero engine deps.

Mirrors Unity PortResolver.cs logic. Engine-specific TCP binding
wraps these pure functions.

P13-NOTE: KPI justification — shared port resolution for all engine bridges.
Consumer: Unity (via constants.py env-override pattern). Godot and UE should adopt.
"""
from __future__ import annotations

import json
import os

__all__ = [
    "resolve_port",
    "is_valid_port",
    "is_same_port_attempt",
    "backoff_delay_ms",
    "find_free_port",
]

_PORT_MIN = 1024
_PORT_MAX = 65535


def is_valid_port(port: int) -> bool:
    return _PORT_MIN <= port <= _PORT_MAX


def resolve_port(
    env_key: str,
    settings_port: int | None,
    cache_json: str | None,
    default_port: int,
) -> int:
    """Resolve port: env → settings → cache → default."""
    env_val = os.environ.get(env_key)
    if env_val is not None:
        try:
            p = int(env_val)
            if is_valid_port(p):
                return p
        except ValueError:
            pass

    if settings_port is not None and is_valid_port(settings_port):
        return settings_port

    if cache_json:
        try:
            data = json.loads(cache_json)
            p = data.get("port")
            if isinstance(p, int) and is_valid_port(p):
                return p
        except (json.JSONDecodeError, TypeError):
            pass

    return default_port


def is_same_port_attempt(attempt: int, max_attempts: int) -> bool:
    """True when this attempt should retry the same port (not fallback)."""
    return attempt < max_attempts


def backoff_delay_ms(attempt_index: int, base_delay_ms: int) -> int:
    return base_delay_ms * (attempt_index + 1)


def find_free_port(
    start: int,
    end: int,
    skip: set[int] | None = None,
) -> int | None:
    """Scan [start, end] for a bindable port. Returns None if all taken.

    Engine code should call this, then bind the returned port.
    For TCP probe, use engine-specific socket binding.
    """
    import socket

    skip = skip or set()
    for port in range(start, end + 1):
        if port in skip:
            continue
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind(("127.0.0.1", port))
                return port
        except OSError:
            continue

    # OS-assigned fallback
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
            if port not in (skip or set()):
                return port
    except OSError:
        pass
    return None

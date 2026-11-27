"""Timeline/keyframe system contract — experimental (C0: 0 consumers, KPI: multi-engine roadmap)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

__all__ = ["ITimelineSystem"]


class ITimelineSystem(ABC):
    """Timeline track, keyframe, and playback contract."""

    @abstractmethod
    async def list_tracks(self, object_path: str) -> list[dict]: ...

    @abstractmethod
    async def add_track(self, object_path: str, track_type: str, target: str) -> dict: ...

    @abstractmethod
    async def set_keyframe(
        self, object_path: str, track: str, time: float, value: Any
    ) -> dict: ...

    @abstractmethod
    async def get_keyframes(self, object_path: str, track: str) -> list[dict]: ...

    @abstractmethod
    async def remove_track(self, object_path: str, track: str) -> dict: ...

    @abstractmethod
    async def play_timeline(self, object_path: str, from_time: float = 0.0) -> dict: ...

    @abstractmethod
    async def stop_timeline(self, object_path: str) -> dict: ...

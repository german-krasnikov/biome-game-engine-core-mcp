"""VFX/particle system contract — experimental (C0: 0 consumers, KPI: multi-engine roadmap)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

__all__ = ["IVFXSystem"]


class IVFXSystem(ABC):
    """Particle system inspection, mutation, and playback contract."""

    @abstractmethod
    async def get_particle_system(self, object_path: str) -> dict: ...

    @abstractmethod
    async def set_particle_property(self, object_path: str, prop: str, value: Any) -> dict: ...

    @abstractmethod
    async def play_particles(self, object_path: str) -> dict: ...

    @abstractmethod
    async def stop_particles(self, object_path: str) -> dict: ...

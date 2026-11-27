"""Material system contract — experimental (C0: 0 consumers, KPI: multi-engine roadmap)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any

__all__ = ["IMaterialSystem", "MaterialPropertyType", "MaterialPropertyInfo"]


class MaterialPropertyType(str, Enum):
    COLOR = "color"
    FLOAT = "float"
    TEXTURE = "texture"
    VECTOR = "vector"
    BOOL = "bool"
    INT = "int"


@dataclass(frozen=True)
class MaterialPropertyInfo:
    name: str
    type: MaterialPropertyType
    value: Any = None


class IMaterialSystem(ABC):
    """Material creation, inspection, and mutation contract."""

    @abstractmethod
    async def create_material(self, path: str, shader: str | None = None) -> dict: ...

    @abstractmethod
    async def get_material(
        self, path: str | None = None, object_path: str | None = None, slot: int = 0
    ) -> dict: ...

    @abstractmethod
    async def set_material_property(self, path: str, prop: str, value: Any) -> dict: ...

    @abstractmethod
    async def assign_material(
        self, object_path: str, material_path: str, slot: int = 0
    ) -> dict: ...

    @abstractmethod
    async def list_material_properties(self, path: str) -> list[MaterialPropertyInfo]: ...

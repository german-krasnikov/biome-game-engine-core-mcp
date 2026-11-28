"""ToolSchema: typed representation of a parsed .biome tool definition.

P13-NOTE: KPI justification — typed DSL tool definitions for all engine codegen.
Consumer: Godot (generate_catalog.py), UE (generate_catalog.py). Unity uses biome-dsl toolchain.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ToolEffect(Enum):
    RO = "RO"
    RW = "RW"


@dataclass
class ArgSchema:
    name: str
    type: str  # str, int, float, bool
    default: str | None = None
    description: str = ""
    internal_name: str | None = None  # AS keyword


@dataclass
class ToolSchema:
    name: str
    category: str
    effect: ToolEffect
    summary: str
    args: list[ArgSchema] = field(default_factory=list)
    forward: bool = False
    handler: str = ""
    module: str = ""
    func: str = ""
    cmd: str = ""
    level: int | str = 5  # 1-5 or "ALWAYS"
    tags: list[str] = field(default_factory=list)
    blast: int | None = None
    expect: str | None = None
    reads: list[str] = field(default_factory=list)
    actions: list[str] = field(default_factory=list)

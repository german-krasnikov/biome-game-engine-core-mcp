# P13-NOTE: KPI justification — shared status model for plugin UI/status bar.
# Consumer: Godot (via DSL-generated settings.biome → StatusModel). Unity pending.
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

__all__ = ["State", "SubState", "StatusColor", "StatusPalette", "StatusModel"]


class State(Enum):
    Down = "Down"
    Listen = "Listen"
    Up = "Up"
    ChatActive = "ChatActive"


class SubState(Enum):
    OK = "OK"
    Compiling = "Compiling"
    PortMismatch = "PortMismatch"
    BindFailed = "BindFailed"
    CompileFailed = "CompileFailed"


@dataclass
class StatusColor:
    text: str
    chip_bg: str
    chip_border: str
    dot: str
    halo: str


@dataclass
class StatusPalette:
    down: StatusColor
    listen: StatusColor
    up: StatusColor
    chat: StatusColor

    @classmethod
    def default(cls) -> StatusPalette:
        """Brand-neutral palette. Swap values per engine/theme."""
        return cls(
            down=StatusColor(
                text="#888888", chip_bg="#2a2a2a", chip_border="#444444",
                dot="#888888", halo="#00000000",
            ),
            listen=StatusColor(
                text="#aaaaaa", chip_bg="#1a2a3a", chip_border="#2a4a6a",
                dot="#77aaff", halo="#77aaff22",
            ),
            up=StatusColor(
                text="#44ff44", chip_bg="#1a2f1a", chip_border="#2a6a2a",
                dot="#44ff44", halo="#44ff4433",
            ),
            chat=StatusColor(
                text="#ff88ff", chip_bg="#2f1a2f", chip_border="#6a2a6a",
                dot="#ff88ff", halo="#ff88ff33",
            ),
        )


class StatusModel:
    """Pure state model — zero engine deps. Mirrors MCPStatusModel.cs."""

    @staticmethod
    def get_substate(
        is_compiling: bool,
        port_mismatch: bool,
        bind_failed: bool,
        compile_failed: bool,
    ) -> SubState:
        if bind_failed:
            return SubState.BindFailed
        if compile_failed:
            return SubState.CompileFailed
        if is_compiling:
            return SubState.Compiling
        if port_mismatch:
            return SubState.PortMismatch
        return SubState.OK

    @staticmethod
    def get_state(
        is_running: bool,
        is_connected: bool,
        is_chat_running: bool = False,
    ) -> State:
        if not is_running:
            return State.Down
        if is_connected:
            return State.Up
        if is_chat_running:
            return State.ChatActive
        return State.Listen

    @staticmethod
    def get_css_key(state: State) -> str:
        return {
            State.Up:         "up",
            State.Listen:     "listen",
            State.ChatActive: "chat",
            State.Down:       "down",
        }[state]

    @staticmethod
    def get_label(
        state: State,
        port: int,
        sub: SubState = SubState.OK,
    ) -> str:
        if sub == SubState.BindFailed:
            return "BIND FAILED"
        if sub == SubState.CompileFailed:
            return "COMPILE ERROR"
        return {
            State.Up:         f"ONLINE :{port}",
            State.Listen:     "LISTENING",
            State.ChatActive: "CHAT MODE",
            State.Down:       "OFFLINE",
        }[state]

    @staticmethod
    def get_sub(
        state: State,
        sub: SubState = SubState.OK,
    ) -> str:
        if sub == SubState.BindFailed:
            return "bind failed — port in use"
        if sub == SubState.CompileFailed:
            return "compile failed"
        if sub == SubState.Compiling:
            return "compiling — clients wait"
        if sub == SubState.PortMismatch:
            return "port fallback — check config"
        return {
            State.Up:         "client connected",
            State.Listen:     "no client",
            State.ChatActive: "chat backend active",
            State.Down:       "server stopped",
        }[state]

    @staticmethod
    def get_pill(
        state: State,
        port: int,
        display_name: str,
        sub: SubState = SubState.OK,
    ) -> str:
        if sub in (SubState.BindFailed, SubState.CompileFailed):
            return f"{display_name} err"
        if sub == SubState.Compiling:
            return f"{display_name} ..."
        if sub == SubState.PortMismatch:
            return f"{display_name} :{port}"
        return {
            State.Up:         f"{display_name} :{port}",
            State.Listen:     f"{display_name} ...",
            State.ChatActive: f"{display_name} Chat",
            State.Down:       f"{display_name} off",
        }[state]

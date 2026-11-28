"""Pure sync protocol types for Biome editor integrations.

No I/O, no async, no engine dependencies.

P13-NOTE: KPI justification — shared sync/compile protocol parsing for all engines.
Consumer: Unity (sync_unity), Godot (build_csharp), UE (sync_ue). Wire via ICompileSystem.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class SyncState(str, Enum):
    IDLE = "idle"
    BUILDING = "building"
    RELOADING = "reloading"
    READY = "ready"
    FAILED = "failed"


@dataclass(frozen=True)
class SyncStatus:
    state: SyncState
    epoch: int = 0
    stamp: str = ""
    error: str = ""


def parse_sync_ack(data: str) -> SyncStatus:
    """Parse 'build: ok\nreload: pending' style wire responses into SyncStatus."""
    if not data.strip():
        return SyncStatus(state=SyncState.IDLE)

    lines = data.strip().splitlines()
    kv: dict[str, str] = {}
    error_msg = ""

    for line in lines:
        if line.lower().startswith("build failed"):
            error_msg = line.partition(": ")[2] if ": " in line else line
        elif ": " in line:
            k, _, v = line.partition(": ")
            kv[k.strip().lower()] = v.strip()

    if error_msg or kv.get("build", "").startswith("failed"):
        return SyncStatus(state=SyncState.FAILED, error=error_msg or kv.get("build", ""))

    epoch = int(kv["epoch"]) if "epoch" in kv and kv["epoch"].isdigit() else 0
    stamp = kv.get("stamp", "")

    reload_val = kv.get("reload", "")
    if reload_val in ("pending", "building"):
        state = SyncState.RELOADING
    else:
        state = SyncState.READY

    return SyncStatus(state=state, epoch=epoch, stamp=stamp)


def should_wait_for_reconnect(status: SyncStatus) -> bool:
    """Returns True if the sync triggers an assembly reload that kills TCP."""
    return status.state in (SyncState.BUILDING, SyncState.RELOADING)


def is_terminal(state: SyncState) -> bool:
    return state in (SyncState.READY, SyncState.FAILED, SyncState.IDLE)

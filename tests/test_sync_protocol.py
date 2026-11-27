"""TDD tests for biome_editor.sync_protocol.

Red phase: written before implementation.
"""
from __future__ import annotations

import pytest


# --- SyncState enum ---

def test_sync_state_has_expected_values():
    from biome_editor.sync_protocol import SyncState
    assert SyncState.IDLE == "idle"
    assert SyncState.BUILDING == "building"
    assert SyncState.RELOADING == "reloading"
    assert SyncState.READY == "ready"
    assert SyncState.FAILED == "failed"


def test_sync_state_is_str_enum():
    from biome_editor.sync_protocol import SyncState
    assert isinstance(SyncState.READY, str)


# --- SyncStatus dataclass ---

def test_sync_status_defaults():
    from biome_editor.sync_protocol import SyncStatus, SyncState
    s = SyncStatus(state=SyncState.IDLE)
    assert s.epoch == 0
    assert s.stamp == ""
    assert s.error == ""


def test_sync_status_is_frozen():
    from biome_editor.sync_protocol import SyncStatus, SyncState
    s = SyncStatus(state=SyncState.READY)
    with pytest.raises((AttributeError, TypeError)):
        s.state = SyncState.FAILED  # type: ignore[misc]


# --- parse_sync_ack ---

def test_parse_sync_ack_build_ok_reload_pending():
    from biome_editor.sync_protocol import parse_sync_ack, SyncState
    status = parse_sync_ack("build: ok\nreload: pending")
    assert status.state == SyncState.RELOADING


def test_parse_sync_ack_build_ok_reload_done():
    from biome_editor.sync_protocol import parse_sync_ack, SyncState
    status = parse_sync_ack("build: ok\nreload: done")
    assert status.state == SyncState.READY


def test_parse_sync_ack_build_failed():
    from biome_editor.sync_protocol import parse_sync_ack, SyncState
    status = parse_sync_ack("build failed (exit 1): syntax error on line 42")
    assert status.state == SyncState.FAILED
    assert "syntax error" in status.error


def test_parse_sync_ack_build_ok_no_reload():
    from biome_editor.sync_protocol import parse_sync_ack, SyncState
    status = parse_sync_ack("build: ok")
    assert status.state == SyncState.READY


def test_parse_sync_ack_empty_string():
    from biome_editor.sync_protocol import parse_sync_ack, SyncState
    status = parse_sync_ack("")
    assert status.state == SyncState.IDLE


def test_parse_sync_ack_epoch_extracted():
    from biome_editor.sync_protocol import parse_sync_ack
    status = parse_sync_ack("build: ok\nepoch: 7")
    assert status.epoch == 7


def test_parse_sync_ack_stamp_extracted():
    from biome_editor.sync_protocol import parse_sync_ack
    status = parse_sync_ack("build: ok\nstamp: abc123")
    assert status.stamp == "abc123"


# --- should_wait_for_reconnect ---

def test_should_wait_building():
    from biome_editor.sync_protocol import should_wait_for_reconnect, SyncState, SyncStatus
    assert should_wait_for_reconnect(SyncStatus(state=SyncState.BUILDING)) is True


def test_should_wait_reloading():
    from biome_editor.sync_protocol import should_wait_for_reconnect, SyncState, SyncStatus
    assert should_wait_for_reconnect(SyncStatus(state=SyncState.RELOADING)) is True


def test_should_not_wait_ready():
    from biome_editor.sync_protocol import should_wait_for_reconnect, SyncState, SyncStatus
    assert should_wait_for_reconnect(SyncStatus(state=SyncState.READY)) is False


def test_should_not_wait_failed():
    from biome_editor.sync_protocol import should_wait_for_reconnect, SyncState, SyncStatus
    assert should_wait_for_reconnect(SyncStatus(state=SyncState.FAILED)) is False


def test_should_not_wait_idle():
    from biome_editor.sync_protocol import should_wait_for_reconnect, SyncState, SyncStatus
    assert should_wait_for_reconnect(SyncStatus(state=SyncState.IDLE)) is False


# --- is_terminal ---

def test_is_terminal_ready():
    from biome_editor.sync_protocol import is_terminal, SyncState
    assert is_terminal(SyncState.READY) is True


def test_is_terminal_failed():
    from biome_editor.sync_protocol import is_terminal, SyncState
    assert is_terminal(SyncState.FAILED) is True


def test_is_terminal_idle():
    from biome_editor.sync_protocol import is_terminal, SyncState
    assert is_terminal(SyncState.IDLE) is True


def test_is_not_terminal_building():
    from biome_editor.sync_protocol import is_terminal, SyncState
    assert is_terminal(SyncState.BUILDING) is False


def test_is_not_terminal_reloading():
    from biome_editor.sync_protocol import is_terminal, SyncState
    assert is_terminal(SyncState.RELOADING) is False


# --- Edge cases (reviewer findings) ---

def test_parse_sync_ack_reload_building_maps_to_reloading():
    from biome_editor.sync_protocol import parse_sync_ack, SyncState
    status = parse_sync_ack("build: ok\nreload: building")
    assert status.state == SyncState.RELOADING


def test_parse_sync_ack_non_numeric_epoch():
    from biome_editor.sync_protocol import parse_sync_ack
    status = parse_sync_ack("build: ok\nepoch: abc")
    assert status.epoch == 0


def test_parse_sync_ack_build_failed_kv_format():
    from biome_editor.sync_protocol import parse_sync_ack, SyncState
    status = parse_sync_ack("build: failed (exit 1): CS0117")
    assert status.state == SyncState.FAILED
    assert "failed" in status.error


# --- __init__ exports ---

def test_exported_from_package():
    import biome_editor
    assert hasattr(biome_editor, "SyncState")
    assert hasattr(biome_editor, "SyncStatus")
    assert hasattr(biome_editor, "parse_sync_ack")
    assert hasattr(biome_editor, "should_wait_for_reconnect")
    assert hasattr(biome_editor, "is_terminal")

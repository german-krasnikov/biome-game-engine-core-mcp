"""Tests for the shared PortResolver logic."""
from __future__ import annotations

import json
import os

import pytest

from biome_editor.port_resolver import (
    backoff_delay_ms,
    find_free_port,
    is_same_port_attempt,
    is_valid_port,
    resolve_port,
)


class TestIsValidPort:
    def test_low(self):
        assert not is_valid_port(0)
        assert not is_valid_port(1023)

    def test_boundaries(self):
        assert is_valid_port(1024)
        assert is_valid_port(65535)

    def test_high(self):
        assert not is_valid_port(65536)

    def test_typical(self):
        assert is_valid_port(9600)


class TestResolvePort:
    def test_env_wins(self, monkeypatch):
        monkeypatch.setenv("TEST_PORT", "9700")
        assert resolve_port("TEST_PORT", 9600, None, 9500) == 9700

    def test_settings_second(self, monkeypatch):
        monkeypatch.delenv("TEST_PORT", raising=False)
        assert resolve_port("TEST_PORT", 9600, None, 9500) == 9600

    def test_cache_third(self, monkeypatch):
        monkeypatch.delenv("TEST_PORT", raising=False)
        cache = json.dumps({"port": 9650})
        assert resolve_port("TEST_PORT", None, cache, 9500) == 9650

    def test_default_last(self, monkeypatch):
        monkeypatch.delenv("TEST_PORT", raising=False)
        assert resolve_port("TEST_PORT", None, None, 9500) == 9500

    def test_invalid_env_skipped(self, monkeypatch):
        monkeypatch.setenv("TEST_PORT", "abc")
        assert resolve_port("TEST_PORT", 9600, None, 9500) == 9600

    def test_invalid_port_in_env_skipped(self, monkeypatch):
        monkeypatch.setenv("TEST_PORT", "80")
        assert resolve_port("TEST_PORT", 9600, None, 9500) == 9600

    def test_bad_cache_json(self, monkeypatch):
        monkeypatch.delenv("TEST_PORT", raising=False)
        assert resolve_port("TEST_PORT", None, "{broken", 9500) == 9500


class TestRetryStrategy:
    def test_same_port_attempts(self):
        assert is_same_port_attempt(0, 6)
        assert is_same_port_attempt(5, 6)
        assert not is_same_port_attempt(6, 6)

    def test_backoff(self):
        assert backoff_delay_ms(0, 400) == 400
        assert backoff_delay_ms(1, 400) == 800
        assert backoff_delay_ms(5, 400) == 2400


class TestFindFreePort:
    def test_finds_a_port(self):
        port = find_free_port(9600, 9699)
        assert port is not None
        assert 9600 <= port <= 9699 or port > 0

    def test_skip_ports(self):
        port = find_free_port(9600, 9601, skip={9600, 9601})
        assert port is not None
        assert port not in {9600, 9601}

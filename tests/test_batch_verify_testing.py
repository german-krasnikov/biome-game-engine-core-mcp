"""Tests for IBatchSystem, IVerifySystem, ITestingSystem ABCs."""
from __future__ import annotations

import pytest


# --- IBatchSystem ---

def test_batch_cannot_instantiate():
    from biome_editor.interfaces.batch import IBatchSystem
    with pytest.raises(TypeError):
        IBatchSystem()


def test_batch_partial_raises():
    from biome_editor.interfaces.batch import IBatchSystem

    class Partial(IBatchSystem):
        pass

    with pytest.raises(TypeError):
        Partial()


def test_batch_full_impl():
    from biome_editor.interfaces.batch import IBatchSystem

    class Concrete(IBatchSystem):
        async def execute_batch(self, commands):
            return {"ok": True}

    obj = Concrete()
    assert isinstance(obj, IBatchSystem)


# --- IVerifySystem ---

def test_verify_cannot_instantiate():
    from biome_editor.interfaces.verify import IVerifySystem
    with pytest.raises(TypeError):
        IVerifySystem()


def test_verify_partial_raises():
    from biome_editor.interfaces.verify import IVerifySystem

    class Partial(IVerifySystem):
        async def validate_references(self):
            return {}

    with pytest.raises(TypeError):
        Partial()


def test_verify_full_impl():
    from biome_editor.interfaces.verify import IVerifySystem

    class Concrete(IVerifySystem):
        async def validate_references(self):
            return {}
        async def scan_scene(self):
            return {}
        async def verify_after_change(self):
            return {}

    obj = Concrete()
    assert isinstance(obj, IVerifySystem)


# --- ITestingSystem ---

def test_testing_cannot_instantiate():
    from biome_editor.interfaces.testing import ITestingSystem
    with pytest.raises(TypeError):
        ITestingSystem()


def test_testing_partial_raises():
    from biome_editor.interfaces.testing import ITestingSystem

    class Partial(ITestingSystem):
        async def run_tests(self, filter="", mode="editor"):
            return {}

    with pytest.raises(TypeError):
        Partial()


def test_testing_full_impl():
    from biome_editor.interfaces.testing import ITestingSystem

    class Concrete(ITestingSystem):
        async def run_tests(self, filter="", mode="editor"):
            return {}
        async def get_test_run(self, run_id):
            return {}

    obj = Concrete()
    assert isinstance(obj, ITestingSystem)


# --- Importable from top-level ---

def test_importable_from_top_level():
    from biome_editor.interfaces import IBatchSystem, IVerifySystem, ITestingSystem
    assert IBatchSystem is not None
    assert IVerifySystem is not None
    assert ITestingSystem is not None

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
    from biome_editor.interfaces import IBatchSystem, ITestingSystem, IVerifySystem
    assert IBatchSystem is not None
    assert IVerifySystem is not None
    assert ITestingSystem is not None


def test_reference_report_matches_dsl_contract():
    import json
    from pathlib import Path

    from biome_editor.interfaces.verify import reference_report
    from biome_editor.reference_examples import check_reference_example

    source = (Path(__file__).parents[1] / "dsl" / "contracts.biome").read_text()
    prefix = "CONST VERIFY_REFERENCES_SCHEMA "
    encoded = next(line.removeprefix(prefix) for line in source.splitlines() if line.startswith(prefix))
    schema = json.loads(json.loads(encoded))
    assert set(schema["required"]) == {"missing_refs", "errors"}
    for field in schema["required"]:
        assert schema["properties"][field] == {"type": "integer", "minimum": 0}
    check_reference_example("live_target", {"missing_refs": 0, "errors": 0})
    check_reference_example("deleted_target", '{"missing_refs":1,"errors":1}')
    assert reference_report({"missing_refs": 1, "errors": 3, "detail": "kept"})["detail"] == "kept"


@pytest.mark.parametrize("response", [{}, "0", {"errors": 0}, {"missing_refs": True, "errors": 1},
                                      {"missing_refs": -1, "errors": 0}, {"missing_refs": 2, "errors": 1}])
def test_reference_example_rejects_malformed_reports(response):
    from biome_editor.reference_examples import check_reference_example

    with pytest.raises(ValueError):
        check_reference_example("deleted_target", response)


def test_reference_example_rejects_constant_zero_validator():
    from biome_editor.reference_examples import check_reference_example

    with pytest.raises(AssertionError, match="deleted_target"):
        check_reference_example("deleted_target", {"missing_refs": 0, "errors": 0})

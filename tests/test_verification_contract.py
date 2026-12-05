import json

import pytest

from biome_editor.interfaces.verify import verification_compile_state, verification_report
from biome_editor.reference_examples import check_verification_example


@pytest.mark.parametrize(("report", "state"), [
    ({
        "scene_uuid": "scene", "passed": False,
        "compile": {"compiling": False, "observed": False, "tracking": False, "errors": 0},
        "references": {"checked": 0, "errors": 0, "complete": False, "limits": ["dirty_scene"]},
    }, "unavailable"),
    ({
        "passed": False,
        "compile": {"compiling": False, "observed": True, "tracking": True, "errors": 1},
        "references": {"checked": 1, "errors": 0, "complete": True},
    }, "failed"),
    ({
        "ok": False, "runtime": "running",
        "compilation": {"state": "succeeded", "compiling": False},
        "references": {"checked": 1, "errors": 1, "scope": "registered_host_references"},
    }, "succeeded"),
    ({
        "ok": True, "runtime": "running", "compilation": {"state": "unavailable"},
        "references": {"checked": 0, "errors": 0, "scope": "registered_host_references"},
    }, "unavailable"),
    ({
        "missing_refs": 1, "errors": 1, "compile": "in_progress",
        "details": [{"actor": "Fixture", "path": "/Game/Deleted.Target"}],
    }, "compiling"),
])
def test_native_verification_is_lossless(report, state):
    assert verification_report(report) is report
    assert verification_report(json.dumps(report)) == report
    assert verification_compile_state(report) == state


@pytest.mark.parametrize("report", [
    "script_errors: (none)\ncompiling: false",
    {"compilation": {"state": "idle"}},
    {"references": {"errors": 0}},
    {"errors": 0, "compile": "idle"},
    {"missing_refs": 2, "errors": 1, "compile": "idle"},
    {"compilation": {"state": "idle"}, "references": {"errors": True}},
    {"compilation": {"state": "healthy"}, "references": {"errors": 0}},
    {"compilation": {"state": "idle"}, "references": {"errors": 0, "complete": "yes"}},
    {"compile": {"compiling": False, "observed": True}, "references": {"errors": 0}},
])
def test_verification_requires_both_observations_and_valid_counts(report):
    with pytest.raises(ValueError):
        verification_report(report)


def test_independent_mutation_and_compile_expectations():
    live = {"compilation": {"state": "idle"}, "references": {"errors": 0, "missing_refs": 0}}
    deleted = {"compilation": {"state": "failed"}, "references": {"errors": 1, "missing_refs": 1}}
    check_verification_example("live_target", live, compile_state="idle")
    check_verification_example("deleted_target", deleted, compile_state="failed")
    with pytest.raises(AssertionError, match="compilation"):
        check_verification_example("deleted_target", deleted, compile_state="idle")
    with pytest.raises(AssertionError, match="errors"):
        check_verification_example("deleted_target", live, compile_state="idle")
    with pytest.raises(AssertionError, match="missing_refs"):
        check_verification_example(
            "deleted_target", {**deleted, "references": {"errors": 1, "missing_refs": 0}},
            compile_state="failed",
        )
    check_verification_example(
        "deleted_target", {**deleted, "references": {"errors": 1}}, compile_state="failed",
    )
    with pytest.raises(AssertionError, match="missing_refs"):
        check_verification_example(
            "deleted_target", {**deleted, "references": {"errors": 1}},
            compile_state="failed", require_missing_refs=True,
        )

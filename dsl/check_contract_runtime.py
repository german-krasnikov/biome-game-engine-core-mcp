"""Compare the compiler's contract values to the Python editor interfaces."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from biome_editor.interfaces.console import CONSOLE_NO_ENTRIES, CONSOLE_NO_ENTRIES_SINCE
from biome_editor.interfaces.verify import _COMPILATION_STATES, reference_report, verification_report
from biome_editor.reference_examples import check_reference_example, check_verification_example

CONSOLE_SENTINELS = {
    "CONSOLE_NO_ENTRIES": CONSOLE_NO_ENTRIES,
    "CONSOLE_NO_ENTRIES_SINCE": CONSOLE_NO_ENTRIES_SINCE,
}


def check_contract(constants: dict[str, str]) -> None:
    schema = json.loads(constants.pop("VERIFY_REFERENCES_SCHEMA"))
    check_verification_contract(constants)
    if constants != CONSOLE_SENTINELS:
        raise ValueError(f"console sentinel declarations {constants!r} differ from runtime {CONSOLE_SENTINELS!r}")

    fields = ("missing_refs", "errors")
    expected = {
        "type": "object",
        "required": sorted(fields),
        "properties": {field: {"type": "integer", "minimum": 0} for field in fields},
    }
    if isinstance(schema, dict) and isinstance(schema.get("required"), list):
        schema["required"] = sorted(schema["required"])
    if json.dumps(schema, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("VERIFY_REFERENCES_SCHEMA differs from the runtime reference report structure")

    check_reference_example("live_target", {"missing_refs": 0, "errors": 0})
    check_reference_example("deleted_target", '{"missing_refs":1,"errors":1}')
    report = {"missing_refs": 1, "errors": 3, "detail": "kept"}
    if reference_report(report) != report:
        raise ValueError("reference_report must preserve editor-specific details")
    for field in fields:
        report = dict.fromkeys(fields, 0)
        del report[field]
        check_rejected(report)
        for invalid in (-1, True, 0.5):
            check_rejected({**report, field: invalid})
    check_rejected({"missing_refs": 2, "errors": 1})


def check_verification_contract(constants: dict[str, str]) -> None:
    if set(constants.pop("VERIFY_COMPILATION_STATES").split()) != _COMPILATION_STATES:
        raise ValueError("VERIFY_COMPILATION_STATES differs from the runtime")
    prefix = "VERIFY_AFTER_CHANGE_"
    names = [name for name in constants if name.startswith(prefix)]
    if not names:
        raise ValueError("Missing verify_after_change examples")
    for name in names:
        example = json.loads(constants.pop(name))
        report = example["report"]
        wire = json.dumps(report)
        if example.get("reject"):
            try:
                verification_report(wire)
            except ValueError:
                continue
            raise ValueError(f"{name}: accepted a report without both observations")
        if verification_report(wire) != report:
            raise ValueError(f"{name}: verification_report must retain the native report")
        check_verification_example(
            example["reference_case"], wire, compile_state=example["compile_state"],
            require_missing_refs=example.get("require_missing_refs", False),
        )


def check_rejected(report: dict) -> None:
    try:
        reference_report(report)
    except ValueError:
        return
    raise ValueError(f"reference_report accepted invalid counts {report!r}")


if __name__ == "__main__":
    check_contract(json.load(sys.stdin))

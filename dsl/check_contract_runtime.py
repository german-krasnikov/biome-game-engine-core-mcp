"""Compare the compiler's contract values to the Python editor interfaces."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from biome_editor.interfaces.console import CONSOLE_NO_ENTRIES, CONSOLE_NO_ENTRIES_SINCE
from biome_editor.interfaces.verify import reference_report
from biome_editor.reference_examples import check_reference_example

CONSOLE_SENTINELS = {
    "CONSOLE_NO_ENTRIES": CONSOLE_NO_ENTRIES,
    "CONSOLE_NO_ENTRIES_SINCE": CONSOLE_NO_ENTRIES_SINCE,
}


def check_contract(constants: dict[str, str]) -> None:
    schema = json.loads(constants.pop("VERIFY_REFERENCES_SCHEMA"))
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


def check_rejected(report: dict) -> None:
    try:
        reference_report(report)
    except ValueError:
        return
    raise ValueError(f"reference_report accepted invalid counts {report!r}")


if __name__ == "__main__":
    check_contract(json.load(sys.stdin))

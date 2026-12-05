"""Run the editor verification contract against representative fixture payloads."""
import argparse
import json

from biome_editor.interfaces.verify import (
    reference_counts,
    verification_compile_state,
    verification_report,
)

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("task", choices=["verify", "compile"])
args = parser.parse_args()

if args.task == "verify":
    native_reply = {
        "compilation": {"state": "idle", "errors": 0},
        "references": {
            "errors": 2,
            "missing_refs": 1,
            "complete": True,
            "scope": "active scene",
        },
    }
    report = verification_report(json.dumps(native_reply))
    missing, errors = reference_counts(report["references"])
    print(f"Compiler: {verification_compile_state(report)}")
    print(f"Reference scan: {missing} missing, {errors} errors ({report['references']['scope']})")
else:
    for label, observed in [("No compiler observation", False), ("Observed idle compiler", True)]:
        native_reply = {
            "compile": {"compiling": False, "observed": observed, "errors": 0},
            "references": {"errors": 0, "missing_refs": 0, "scope": "active scene", "complete": True},
        }
        print(f"{label}: {verification_compile_state(native_reply)}")

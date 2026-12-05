"""Exercise normalized editor evidence with representative fixture payloads."""
import argparse

from biome_editor.interfaces.verify import verification_compile_state, verification_report

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("task", choices=["limited", "invalid", "failed"])
task = parser.parse_args().task
report = {
    "compilation": {"state": "idle", "errors": 0},
    "references": {"errors": 0, "missing_refs": 0, "scope": "selected actors", "complete": False},
}
if task == "limited":
    observed = verification_report(report)
    refs = observed["references"]
    assert refs["complete"] is False
    print(f"Reference scan: {refs['scope']}, {refs['missing_refs']} missing, incomplete.")
    print("No whole-scene result was established.")
elif task == "invalid":
    report["references"].update(missing_refs=-1)
    try:
        verification_report(report)
    except ValueError as exc:
        print(f"Report rejected: {exc}")
    else:
        raise AssertionError("Invalid reference count was accepted")
else:
    report["compilation"] = {"state": "failed", "errors": 2}
    observed = verification_report(report)
    assert verification_compile_state(observed) == "failed"
    print(f"Compilation: {verification_compile_state(observed)} ({observed['compilation']['errors']} errors).")
    print(f"Reference scan errors: {observed['references']['errors']}.")

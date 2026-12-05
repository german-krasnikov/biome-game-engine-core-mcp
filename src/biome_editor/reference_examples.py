"""Conformance examples for an isolated scene with one reference and no other errors."""

import json
from importlib.resources import files

from .interfaces.verify import _verification_evidence, reference_counts


def _expected(case: str) -> dict:
    examples = json.loads(files("biome_editor").joinpath("reference_examples.json").read_text(encoding="utf-8"))
    return examples[case]


def check_reference_example(case: str, response: object) -> None:
    expected = reference_counts(_expected(case))
    actual = reference_counts(response)
    if actual != expected:
        raise AssertionError(f"{case}: expected {expected}, got {actual}")


def check_verification_example(
    case: str, response: object, *, compile_state: str, require_missing_refs: bool = False,
) -> None:
    """Check independent reference/compile expectations for a one-reference fixture."""
    _, references, actual_state = _verification_evidence(response)
    expected = _expected(case)
    for field in ("errors", "missing_refs"):
        if field == "missing_refs" and field not in references and not require_missing_refs:
            continue
        if references.get(field) != expected[field]:
            raise AssertionError(f"{case}: expected {field}={expected[field]}, got {references.get(field)!r}")
    if actual_state != compile_state:
        raise AssertionError(f"{case}: expected compilation={compile_state}, got {actual_state}")

"""Conformance examples for an isolated scene with one reference and no other errors."""

import json
from importlib.resources import files

from .interfaces.verify import reference_counts


def check_reference_example(case: str, response: object) -> None:
    examples = json.loads(files("biome_editor").joinpath("reference_examples.json").read_text(encoding="utf-8"))
    expected = reference_counts(examples[case])
    actual = reference_counts(response)
    if actual != expected:
        raise AssertionError(f"{case}: expected {expected}, got {actual}")

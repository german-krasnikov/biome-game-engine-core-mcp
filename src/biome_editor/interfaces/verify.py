from __future__ import annotations

import json
from abc import ABC, abstractmethod


def reference_report(response: object) -> dict:
    """Decode a native report. Preserve editor-specific details alongside the counts."""
    if isinstance(response, str):
        response = json.loads(response)
    if not isinstance(response, dict):
        raise ValueError("Expected a reference report object")
    missing = response.get("missing_refs")
    errors = response.get("errors")
    if type(missing) is not int or type(errors) is not int or not 0 <= missing <= errors:
        raise ValueError("Expected integer counts with 0 <= missing_refs <= errors")
    return response


def reference_counts(response: object) -> tuple[int, int]:
    """Return (missing references, total errors) from a dict or its JSON encoding."""
    report = reference_report(response)
    return report["missing_refs"], report["errors"]


_COMPILATION_STATES = frozenset({"idle", "compiling", "succeeded", "failed", "unavailable"})


def _count(record: dict, key: str) -> int:
    value = record.get(key)
    if type(value) is not int or value < 0:
        raise ValueError(f"{key} must be a nonnegative integer")
    return value


def _compile_state(report: dict, *, nested: bool) -> str:
    if "compilation" in report:
        compilation = report["compilation"]
        if not isinstance(compilation, dict):
            raise ValueError("Expected compilation state object")
        state = compilation.get("state")
        if not isinstance(state, str) or state not in _COMPILATION_STATES:
            raise ValueError("Unknown compilation state")
        if "errors" in compilation:
            _count(compilation, "errors")
        return state
    compile_report = report.get("compile")
    if not nested and isinstance(compile_report, str) and compile_report in {"idle", "in_progress"}:
        return "compiling" if compile_report == "in_progress" else "idle"
    if isinstance(compile_report, dict):
        compiling, observed = compile_report.get("compiling"), compile_report.get("observed")
        if type(compiling) is not bool or type(observed) is not bool:
            raise ValueError("Expected boolean compile.compiling and compile.observed")
        errors = _count(compile_report, "errors")
        if compiling:
            return "compiling"
        if errors:
            return "failed"
        return "idle" if observed else "unavailable"
    raise ValueError("Expected compilation evidence")


def _verification_evidence(response: object) -> tuple[dict, dict, str]:
    if isinstance(response, str):
        response = json.loads(response)
    if not isinstance(response, dict):
        raise ValueError("Expected a verification report object")
    nested = "references" in response
    if nested:
        references = response["references"]
        if not isinstance(references, dict):
            raise ValueError("Expected references report object")
        _count(references, "errors")
        if "missing_refs" in references:
            reference_report(references)
        if "complete" in references and type(references["complete"]) is not bool:
            raise ValueError("references.complete must be boolean")
        if "scope" in references and not (
            isinstance(references["scope"], str) and references["scope"].strip()
        ):
            raise ValueError("references.scope must be a nonempty string")
    else:
        references = reference_report(response)
    return response, references, _compile_state(response, nested=nested)


def verification_report(response: object) -> dict:
    """Validate both post-change observations; retain the editor's complete wire report.

    An idle compiler or an incomplete reference scan does not establish a pass.
    Failed, pending and unavailable observations are valid evidence, not transport errors.
    """
    report, _, _ = _verification_evidence(response)
    return report


def verification_compile_state(response: object) -> str:
    """Project the compile observation without converting native flags into a pass."""
    _, _, state = _verification_evidence(response)
    return state


class IVerifySystem(ABC):
    """Editor verification and validation contract."""

    @abstractmethod
    async def validate_references(self) -> dict:
        """Return missing_refs and errors. The total includes every missing reference."""

    @abstractmethod
    async def scan_scene(self) -> dict:
        """Scan the current scene for common issues."""

    @abstractmethod
    async def verify_after_change(self) -> dict:
        """Return compile and reference observations accepted by verification_report."""

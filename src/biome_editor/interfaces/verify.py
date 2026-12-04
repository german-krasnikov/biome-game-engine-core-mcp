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
        """Post-mutation verification: compile status + reference check."""

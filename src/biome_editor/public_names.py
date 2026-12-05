"""Conformance of an engine's full public tool catalog to its shared vocabulary."""

import json
from collections import Counter
from collections.abc import Iterable
from importlib.resources import files


def public_vocabulary(engine: str) -> dict[str, str | None]:
    """Return canonical capabilities and their retired spellings for one engine."""
    catalogs = json.loads(files("biome_editor").joinpath("public_names.json").read_text(encoding="utf-8"))
    try:
        return catalogs[engine]
    except KeyError:
        raise ValueError(f"Unknown engine {engine!r}") from None


def validate_public_catalog(engine: str, names: Iterable[str]) -> None:
    """Check full product declarations. Restricted client views may expose a subset."""
    canonical = public_vocabulary(engine)
    declared = Counter(iter(names))
    issues = {
        "duplicate": [name for name, count in declared.items() if count > 1],
        "retired": declared.keys() & {old for old in canonical.values() if old},
        "missing": canonical.keys() - declared.keys(),
    }
    errors = [f"{kind} {', '.join(sorted(found))}" for kind, found in issues.items() if found]
    if errors:
        raise ValueError(f"{engine} public tools: {'; '.join(errors)}")

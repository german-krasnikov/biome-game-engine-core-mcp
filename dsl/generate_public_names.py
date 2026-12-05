"""Compile the shared public naming contract with the pinned Biome data reader."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

from product_codegen import emit

DSL = Path(__file__).resolve().parent
ENGINES = ("cocos", "construct3", "godot", "libgdx", "roblox", "unity", "unreal")
NAME = re.compile(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*")


def compile_names(records: list[dict]) -> dict:
    by_engine = {engine: {} for engine in ENGINES}
    capabilities = set()
    for row in records:
        if row["tag"] != "OP" or not isinstance(row["value"], dict):
            raise ValueError(f"Expected an OP record, received {row!r}")
        values = dict(row["value"])
        canonical = values.pop("id", None)
        if not isinstance(canonical, str) or not NAME.fullmatch(canonical) or canonical in capabilities or not values:
            raise ValueError(f"Invalid or duplicate capability {canonical}")
        capabilities.add(canonical)
        for engine, previous in values.items():
            if engine not in by_engine:
                raise ValueError(f"Unknown engine {engine} for {canonical}")
            if previous is not True and (
                not isinstance(previous, str) or not NAME.fullmatch(previous) or previous == canonical
            ):
                raise ValueError(f"Invalid previous name {previous!r} for {engine}.{canonical}")
            by_engine[engine][canonical] = None if previous is True else previous
    for engine, operations in by_engine.items():
        retired = [old for old in operations.values() if old is not None]
        if len(set(retired)) != len(retired) or set(retired).intersection(operations):
            raise ValueError(f"Catalog cutover would be ambiguous for {engine}")
    return by_engine


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=("check",))
    args = parser.parse_args()
    source = DSL / "public-names.core-data"
    records = json.loads(subprocess.check_output([
        os.environ["BIOME_NODE"], os.environ["BIOME_CLI"], "read", str(source), "--format", "json",
    ]))
    target = DSL.parent / "src/biome_editor/public_names.json"
    output = json.dumps(compile_names(records), indent=2, sort_keys=True) + "\n"
    if trace := os.environ.get("BIOME_CHECK_TRACE"):
        with open(trace, "a") as out:
            print(source, file=out)
    raise SystemExit(0 if emit({target: output}, check=args.mode == "check") else 1)

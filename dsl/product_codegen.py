"""Run an engine's pinned project and its product-specific native generation step."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def run_project(dsl: Path, *, check: bool, source: Path, default_source: Path,
                router: Path, default_router: Path, native_args: list[str]) -> int:
    toolchain = Path(os.environ.get("BIOME_DSL_ROOT", dsl.parent.parent / "biome-dsl")).resolve()
    cli = toolchain / "implementations/typescript/packages/biome/src/bin.mjs"
    command = [os.environ.get("BIOME_NODE", "node"), str(cli), "generate", "--project"]
    flags = ["--check"] if check else []
    env = dict(os.environ, BIOME_PRODUCT_PYTHON=sys.executable)
    if not native_args:
        return subprocess.call([*command, str(dsl), *flags], cwd=dsl.parent, env=env)

    # Alternate input/output paths render the same declared templates as the normal build.
    # Only the native step receives product-specific CLI options.
    with TemporaryDirectory() as tmp:
        project = Path(tmp)
        manifest = (dsl / "biome.project").read_text()
        manifest = manifest.replace("../../biome-game-engine-core-mcp/dsl/constructs",
                                    str(Path(__file__).resolve().parent / "constructs"))
        manifest = manifest.replace("{dir}/" + default_source.name, str(source))
        for line in manifest.splitlines():
            if " render " in line:
                target = line.split()[-1]
                if (dsl / target.replace("{dir}/", "")).resolve().parent == default_router:
                    manifest = manifest.replace(target, str(router / Path(target).name))
        manifest = "\n".join(line for line in manifest.splitlines() if " script " not in line)
        (project / "biome.project").write_text(manifest + "\n")
        status = subprocess.call([*command, tmp, *flags], cwd=dsl.parent, env=env)
        if status:
            return status
        return subprocess.call([sys.executable, str(dsl / "generate.py"), "--native",
                                *flags, *native_args], cwd=dsl.parent, env=env)


def emit(outputs: dict[Path, str], *, check: bool) -> bool:
    valid = True
    for path, text in outputs.items():
        data = text.encode("utf-8")
        if path.exists() and path.read_bytes() == data:
            continue
        if check:
            print(f"stale: {path}", file=sys.stderr)
            valid = False
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    return valid


def content_lock(root: Path, sources: list[Path], targets: list[Path]) -> str:
    def digests(paths: list[Path]) -> dict[str, str]:
        return {str(p.relative_to(root).as_posix()): "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(paths)}
    return json.dumps({"schema": 1, "sources": digests(sources), "targets": digests(targets)},
                      indent=2) + "\n"

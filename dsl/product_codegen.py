"""Run an engine's pinned project and its product-specific native generation step."""
from __future__ import annotations

import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

# What `biome` is made of, under implementations/typescript of its checkout: a commit that changes none of these keeps
# a TOOLCHAIN pin valid. Outside packages/ only the files that `biome` reads or that build it belong here.
TOOL_PATHS = ("packages", "scripts/architecture.layers", "scripts/build-biome.mjs",
              "experiments/eval/diagnostics.biome", "package.json", "package-lock.json", "tsconfig.base.json",
              "constructs.lock")


def require_toolchain(checkout: Path, pin: str) -> None:
    """Raise unless the tool in the checkout (commits, index, working tree, untracked files) equals commit `pin`."""
    head = "no commit"

    def git(*args: str) -> list[str]:
        done = subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True)
        if done.returncode:
            raise RuntimeError(f"Toolchain mismatch: cannot compare {checkout} at {head} with pin {pin}: "
                               f"{done.stderr.strip()}")
        return done.stdout.splitlines()

    head = git("rev-parse", "HEAD")[0]
    if git("rev-parse", "--verify", f"{pin}^{{commit}}") != [pin]:
        raise RuntimeError(f"Toolchain mismatch: {checkout} at {head}: pin {pin} is not a commit id")
    paths = [f":(top)implementations/typescript/{path}" for path in TOOL_PATHS]
    differ = git("diff", "--name-only", "--no-renames", pin, "--", *paths)
    differ += [line[3:] for line in git("status", "--porcelain", "--untracked-files=all", "--", *paths)]
    if differ:
        raise RuntimeError(f"Toolchain mismatch: {checkout} at {head} differs from pin {pin} in {differ[0]}")


def run_project(dsl: Path, *, check: bool, source: Path, default_source: Path,
                router: Path, default_router: Path, native_args: list[str]) -> int:
    toolchain = Path(os.environ.get("BIOME_DSL_ROOT", dsl.parent.parent / "biome-dsl")).resolve()
    cli = toolchain / "implementations/typescript/packages/biome/src/bin.mjs"
    command = [os.environ.get("BIOME_NODE", "node"), str(cli), "generate", "--project"]
    flags = ["--check"] if check else []
    manifest = (dsl / "biome.project").read_text()
    pin = next(line.split()[1] for line in manifest.splitlines() if line.startswith("TOOLCHAIN "))
    try:
        require_toolchain(toolchain, pin)
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
    if not native_args:
        return subprocess.call([*command, str(dsl), *flags], cwd=dsl.parent)

    # Alternate input/output paths render the same declared templates as the normal build.
    # Only the native step receives product-specific CLI options.
    with TemporaryDirectory() as tmp:
        project = Path(tmp)
        (project / "constructs").symlink_to(Path(__file__).resolve().parent / "constructs", target_is_directory=True)
        (project / default_source.name).symlink_to(source)
        if not check:
            router.mkdir(parents=True, exist_ok=True)
        (project / "editor").symlink_to(router, target_is_directory=True)
        manifest = manifest.replace("../../biome-game-engine-core-mcp/dsl/constructs", "constructs")
        for line in manifest.splitlines():
            if " render " in line:
                target = line.split()[-1]
                if (dsl / target.replace("{dir}/", "")).resolve().parent == default_router:
                    manifest = manifest.replace(target, "{dir}/editor/" + Path(target).name)
        manifest = "\n".join(line for line in manifest.splitlines() if " script " not in line)
        (project / "biome.project").write_text(manifest + "\n")
        status = subprocess.call([*command, tmp, *flags], cwd=dsl.parent)
        if status:
            return status
        return subprocess.call([sys.executable, str(dsl / "generate.py"), "--native",
                                *flags, *native_args], cwd=dsl.parent)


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


def read_tool_catalog(path: Path | str, no_default: object) -> list[dict]:
    """Project validated compiler bindings onto the Python printers' existing input."""
    here = Path(__file__).resolve().parent
    toolchain = Path(os.environ.get("BIOME_DSL_ROOT", here.parent.parent / "biome-dsl"))
    cli = Path(os.environ.get("BIOME_CLI", toolchain / "implementations/typescript/packages/biome/src/bin.mjs"))
    raw = subprocess.check_output([os.environ.get("BIOME_NODE", "node"), str(here / "read-tool-catalog.mjs"),
                                   str(cli.resolve()), str(Path(path).resolve())])
    tools = json.loads(raw)
    for tool in tools:
        for arg in tool["args"]:
            if arg["required"]:
                arg["default"] = no_default
            else:
                try:
                    arg["default"] = ast.literal_eval(arg["default"])
                except (SyntaxError, ValueError):
                    pass  # A symbolic default is a string.
    return tools

def retired_public_names(engine: str) -> dict[str, str]:
    """Export the stored-setting key migration for a native engine build."""
    data = Path(__file__).resolve().parents[1] / "src/biome_editor/public_names.json"
    vocabulary = json.loads(data.read_text(encoding="utf-8"))[engine]
    return {previous: canonical for canonical, previous in vocabulary.items() if previous is not None}

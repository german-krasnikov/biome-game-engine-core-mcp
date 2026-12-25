"""The TOOLCHAIN check of dsl/product_codegen.py: the tool of the Biome checkout must equal the pin; the rest moves."""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dsl"))
from product_codegen import require_toolchain  # noqa: E402

TOOL_FILE = "implementations/typescript/packages/biome/src/bin.mjs"
LAYERS_FILE = "implementations/typescript/scripts/architecture.layers"


def git(cwd: Path, *args: str) -> str:
    command = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args]
    return subprocess.check_output(command, cwd=cwd, text=True).strip()


def commit(cwd: Path, path: str, text: str) -> str:
    (cwd / path).parent.mkdir(parents=True, exist_ok=True)
    (cwd / path).write_text(text)
    git(cwd, "add", "--all")
    git(cwd, "commit", "--quiet", "-m", path)
    return git(cwd, "rev-parse", "HEAD")


@pytest.fixture
def checkout(tmp_path):
    git(tmp_path, "init", "--quiet")
    commit(tmp_path, TOOL_FILE, "tool\n")
    return tmp_path, commit(tmp_path, LAYERS_FILE, "layers\n")


def test_a_commit_that_touches_only_a_document_passes(checkout):
    path, pin = checkout
    commit(path, "docs/note.md", "note\n")
    (path / "untracked.md").write_text("outside the tool\n")
    require_toolchain(path, pin)


@pytest.mark.parametrize("change", [
    pytest.param(lambda path: (path / TOOL_FILE).write_text("changed\n"), id="changed"),
    pytest.param(lambda path: commit(path, TOOL_FILE, "changed\n"), id="committed"),
    pytest.param(lambda path: commit(path, LAYERS_FILE, "changed\n"), id="outside-packages"),
    pytest.param(lambda path: (path / TOOL_FILE).with_name("new.mjs").write_text("new\n"), id="untracked"),
    pytest.param(lambda path: (path / TOOL_FILE).unlink(), id="deleted"),
    pytest.param(lambda path: ((path / TOOL_FILE).write_text("staged\n"), git(path, "add", TOOL_FILE),
                               (path / TOOL_FILE).write_text("tool\n")), id="staged-only"),
])
def test_a_tool_file_that_differs_from_the_pin_fails_and_is_named(checkout, change):
    path, pin = checkout
    change(path)
    head = git(path, "rev-parse", "HEAD")
    with pytest.raises(RuntimeError, match=rf"{head}.*{pin}.*implementations/typescript/"):
        require_toolchain(path, pin)


def test_the_tool_is_compared_from_a_subdirectory_of_the_checkout_too(checkout):
    path, pin = checkout
    (path / TOOL_FILE).write_text("changed\n")
    with pytest.raises(RuntimeError, match="bin.mjs"):
        require_toolchain((path / TOOL_FILE).parent, pin)


@pytest.mark.parametrize("pin", ["f" * 40, "HEAD"])
def test_a_pin_that_is_not_a_commit_id_of_the_checkout_fails(checkout, pin):
    path, head = checkout
    with pytest.raises(RuntimeError, match=rf"{head}.*{pin}"):
        require_toolchain(path, pin)


def test_a_path_that_is_not_a_git_checkout_fails(tmp_path):
    with pytest.raises(RuntimeError, match="(?s)f{40}.*not a git repository"):
        require_toolchain(tmp_path, "f" * 40)


def test_a_git_failure_fails(checkout):
    path, pin = checkout
    (path / ".git" / "index").write_bytes(b"broken")
    with pytest.raises(RuntimeError, match=rf"cannot compare.*{pin}"):
        require_toolchain(path, pin)

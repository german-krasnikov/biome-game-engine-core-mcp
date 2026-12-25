# Maintainer notes

This repository is `biome-editor-core` (import `biome_editor`, Python 3.11+, MIT), a library for people who write game-editor adapters. It provides abstract interfaces, MCP server registration, shared public tool names and rules for verification reports. It has no editor plugin, editor connection or executable, and it judges the shape of a report, not the state of a game.

## Where things live

| Path | Content |
|---|---|
| [src/biome_editor/](../src/biome_editor) | The installed package |
| [dsl/](../dsl) | Declarations, constructs, checks and build helpers. Not in the wheel |
| [docs/](../docs) | The MkDocs site, its images and the gallery scripts |
| [tests/](../tests) | Pytest suite. No game engine needed |
| [.github/workflows/](../.github/workflows) | [ci-python.yml](../.github/workflows/ci-python.yml) and [docs.yml](../.github/workflows/docs.yml) |

## Which file owns which fact

| Fact | Owner |
|---|---|
| What a verification report must contain | [interfaces/verify.py](../src/biome_editor/interfaces/verify.py) |
| Expected counts for a live and a deleted target | [reference_examples.json](../src/biome_editor/reference_examples.json) |
| Declared constants and accept/reject report examples | [dsl/contracts.biome](../dsl/contracts.biome) |
| Public tool names and retired names | [dsl/public-names.core-data](../dsl/public-names.core-data) |
| Method signatures adapters implement | [interfaces/](../src/biome_editor/interfaces) |
| `TOOL`, `CONST` and `CONTRACT_CONST` grammar and templates | [dsl/constructs/](../dsl/constructs) |
| Framework revision (`biome-mcp`) | [pyproject.toml](../pyproject.toml), [uv.lock](../uv.lock) |
| DSL compiler revision | [dsl/biome.project](../dsl/biome.project) |
| Documentation navigation | [mkdocs.yml](../mkdocs.yml) |

Generated, do not edit by hand: [public_names.json](../src/biome_editor/public_names.json) (from `public-names.core-data`), [dsl/project.lock](../dsl/project.lock) (`lock update` only) and `uv.lock`. `reference_examples.json` is written by hand.

## Commands and gates

| Task | Command | CI |
|---|---|---|
| Setup | `uv sync --locked --extra dev` (uv 0.5.22 or later) | uv 0.5.6 and `uv sync --extra dev`. That rewrites `uv.lock`, so CI does not test the committed lock |
| Tests | `uv run --locked --extra dev pytest tests -q` | Python 3.11 and 3.12 on Ubuntu and macOS |
| Lint | `uvx ruff check src/ tests/` | Latest ruff, unpinned. `dsl/` and `docs/` are not linted |
| Docs | `uvx --from mkdocs==1.6.1 mkdocs build --strict` | On pull requests; deploys on push to `master` |
| Gallery, part 1 | `uv run --locked python docs/gallery-example.py verify` (or `compile`) | None. Run by hand |
| Gallery, part 2 | `uv run --locked python docs/gallery-workflow.py limited` (or `invalid`, `failed`) | None. Run by hand |

The strict docs build rejects a relative link from `docs/` to a file outside it; use a GitHub URL there. It does not fail on a broken `#anchor`, so check anchors by hand.

### DSL checks: private compiler, maintainers only

CI does not run these. You need access to the separate `biome-dsl` repository, built at the `TOOLCHAIN` revision in [dsl/biome.project](../dsl/biome.project), next to this checkout. A newer commit passes as long as the files of the tool itself equal that revision (`require_toolchain` in `dsl/product_codegen.py`).

```sh
CLI=../biome-dsl/implementations/typescript/packages/biome/src/bin.mjs
node "$CLI" lock check --project dsl
node "$CLI" generate --check --project dsl
```

`node "$CLI" generate --project dsl` rewrites `public_names.json`. After an intended construct change, run `node "$CLI" lock update --project dsl` and review the diff. The Python package installs and tests without the compiler.

## Who depends on this

From the default branches of the public adapters. Check the adapter before a breaking change. Most pin a revision in `server/pyproject.toml`; Godot and Unreal point at a sibling path instead.

| Adapter | Uses |
|---|---|
| [biome-cocos-mcp](https://github.com/german-krasnikov/biome-cocos-mcp), [biome-libgdx-mcp](https://github.com/german-krasnikov/biome-libgdx-mcp) | Registration, plugins, errors, `IEditorBridge`, port validation, public names, `dsl/constructs`, `dsl/product_codegen.py`. Their tests require one tool for every abstract method in `biome_editor.interfaces.__all__`, or a concrete class for the bridge and plugin interfaces |
| [unity-biome-mcp](https://github.com/german-krasnikov/unity-biome-mcp) | 20 abstract interfaces, all instantiated when its tools are registered; report validation at runtime (`reference_report`, `verification_report`); reference examples; public names, checked at server start by default |
| [biome-roblox-mcp](https://github.com/german-krasnikov/biome-roblox-mcp), [biome-construct3-mcp](https://github.com/german-krasnikov/biome-construct3-mcp) | Registration, exact public names (Construct 3 reads `src/biome_editor/public_names.json` by path), `dsl/constructs`, `dsl/forward_codegen.py`, `dsl/product_codegen.py` |
| [biome-godot-mcp](https://github.com/german-krasnikov/biome-godot-mcp), [biome-unreal-mcp](https://github.com/german-krasnikov/biome-unreal-mcp) | Abstract interfaces, `dsl/constructs`, `dsl/product_codegen.py` |

- The Godot and Unreal CI install this package from the default branch without a revision: a push to `master` reaches them at once.
- Adapter generators import the `dsl/` helpers by path from a sibling checkout named `biome-game-engine-core-mcp`. Renaming a function, `dsl/constructs` or the folder breaks their generation.
- Adapters that pin a commit see a change only when they move the pin. Those with a `CONSTRUCTS EXT … AT` line in `dsl/biome.project` pin `dsl/constructs` there as well: move both.

## Known limits

- No function judges a project. Only the reference example checks pass or fail, and only for a one-reference scene. The adapter decides the rest.
- `scope`, `complete` and, in the nested report, `missing_refs` are optional.
- A stale `public_names.json` passes pytest and CI. Only `generate --check` finds it.
- The DSL check compares constants and examples, not interface signatures.
- The locked constructs are marked `experimental` in `dsl/project.lock`.
- Version 0.1.0 has no release and is not on PyPI.

## Start-page assets

- `docs/assets/film.svg` and `docs/assets/how-it-works.svg` have no generator here.
- The film's values come from the quick start in [README.md](../README.md), which [verification.md](../docs/verification.md#catch-a-false-zero) repeats as evidence: change all three together.
- The quick start pins a commit of this repository; move the pin when the reference check changes.
- The older replays in `docs/assets/` are embedded by [claude-code.md](../docs/claude-code.md) and [cli-gallery.md](../docs/cli-gallery.md). [claude-code-capture.json](../docs/assets/claude-code-capture.json) stores the gallery script output, so a changed message makes it stale.

## Index

- [architecture.md](architecture.md): layers, request path, modules, invariants, failures, extension points.
- [Build an adapter](../docs/adapters.md) and [Verify a change](../docs/verification.md): the user-facing guides.

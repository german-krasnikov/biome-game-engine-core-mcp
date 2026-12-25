# Biome Editor Contracts

**Catch your game-editor adapter when it overlooks a missing reference.**

A Python library for building game engine MCP servers. The adapter is the program you write between an AI client such as Claude and an editor such as Unity, Godot or Unreal.

Python 3.11+ · no engine needed to try it · installs from GitHub, not on PyPI · MIT license

To edit a game today, use the tool for [Unity](https://github.com/german-krasnikov/unity-biome-mcp), [Cocos Creator](https://github.com/german-krasnikov/biome-cocos-mcp) or [libGDX](https://github.com/german-krasnikov/biome-libgdx-mcp) instead. The tools for [Godot](https://github.com/german-krasnikov/biome-godot-mcp) and [Unreal](https://github.com/german-krasnikov/biome-unreal-mcp) (experimental) work from a terminal.

[![A test scene where a lamp was deleted. The first adapter report says errors: 0 and the test fails: expected errors=1, got 0. The fixed adapter says errors: 1, which is right, and the test passes. The lamp stays missing.](docs/assets/film.svg)](docs/verification.md#catch-a-false-zero)

Illustration. The scene is drawn, the test output is real. [See the test and both results](docs/verification.md#catch-a-false-zero).

[Quick start](#quick-start) · [Build an adapter](docs/adapters.md) · [Docs](https://german-krasnikov.github.io/biome-game-engine-core-mcp/)

## Quick Start

You need Git and [uv](https://docs.astral.sh/uv/getting-started/installation/), which downloads Python for you. You do not need a game editor.

**1. Make a project and add the library.** Already have an adapter that uses uv? Skip the first two lines.

```sh
uv init --python 3.12 my-adapter
cd my-adapter
uv add "biome-editor-core @ git+https://github.com/german-krasnikov/biome-game-engine-core-mcp.git@9dd7126e20d796fce2d27c1690e9feba583bff5b"
uv add --dev pytest
```

The package is `biome-editor-core`, the import is `biome_editor`. It brings in FastMCP 4.2.6, and your adapter has to use that version too.

**2. Save this as `test_verify.py`.** The report in it is wrong on purpose: an object is gone, and it says 0 errors.

```python
from biome_editor.reference_examples import check_verification_example


def my_adapter_report():
    # Later: return your adapter's reply.
    return {
        "compilation": {"state": "idle"},
        "references": {"errors": 0},
    }


def test_deleted_target():
    check_verification_example("deleted_target", my_adapter_report(), compile_state="idle")
```

**3. Run the test.** It should fail: the report says 0 errors, the check expects 1.

```sh
uv run pytest -q
```

Look for this in the pytest output:

```text
deleted_target: expected errors=1, got 0
1 failed
```

If you see `No module named 'biome_editor'` or `Failed to spawn: pytest` instead, run `uv run pytest -q` from the project folder.

**4. Correct the report.** Change `"errors": 0` to `"errors": 1` and run the test again:

```text
1 passed
```

**5. Test your own adapter.** Build a scene with one reference and no other errors, then delete the object it points to. Return your adapter's reply from `my_adapter_report`. If it still says 0 errors, the test fails. [All the steps](docs/verification.md#test-your-own-adapter)

No adapter yet? [Start with a small MCP server](docs/adapters.md#start-with-a-small-server).

## An Idle Compiler Is Not a Clean Scene

The compiler can be idle while a scene points at an object that is gone. So a report must hold the compiler state and a reference check. Leave one out, and `verification_report` rejects it:

```python
from biome_editor.interfaces.verify import verification_report

verification_report({"compilation": {"state": "idle"}})  # raises ValueError
```

| Your adapter sends | What the library does |
|---|---|
| Compiler state alone, or a reference check alone | Raises `ValueError` |
| More missing references than errors | Raises `ValueError` |
| A `compile` record where nobody looked: `observed: False`, `compiling: False`, `errors: 0` | Accepts it and reads the state as `unavailable`, not `idle` |
| A partial scan marked `complete: False` | Accepts it and keeps the mark. Your adapter must not call it clean |

## What Your Adapter Gets

- **An MCP server from your tool catalog.** Call `create_engine_server`, add your tools, then call `register_engine_surface`. [Small server to copy](docs/adapters.md#start-with-a-small-server)
- **Interfaces you can pick from.** Implement only what your engine supports, out of 25 abstract Python classes from scene graph to play mode. [Interface table](docs/adapters.md#pick-your-interfaces)
- **Failed editor replies as MCP errors**, not as text. `mcp_tool_result` turns `{"ok": false, "err": "..."}` into a `ToolError`. [Handle replies](docs/adapters.md#register-tools)
- **One report for compiler and scene.** `verification_report` returns your dict unchanged, so your engine's own fields stay in it. [Report fields](docs/verification.md)
- **A test for a live and a broken reference.** `check_verification_example` covers both cases. [Test your adapter](docs/verification.md#test-your-own-adapter)

The Biome servers for [Unity](https://github.com/german-krasnikov/unity-biome-mcp), [Cocos Creator](https://github.com/german-krasnikov/biome-cocos-mcp), [libGDX](https://github.com/german-krasnikov/biome-libgdx-mcp), [Roblox](https://github.com/german-krasnikov/biome-roblox-mcp) and [Construct 3](https://github.com/german-krasnikov/biome-construct3-mcp) depend on this library.

## How It Works

[![An AI client asks your adapter if the scene is clean. Your adapter, with the Biome library inside, inspects the game editor. The compiler state and the scene errors come back in one report: compiler idle, errors 1.](docs/assets/how-it-works.svg)](docs/adapters.md#choose-the-right-layer)

1. Your AI client calls a tool on your adapter. Biome is the library inside that adapter: it sets up the MCP server and defines the interfaces.
2. Your adapter asks the editor through your own plugin and connection.
3. Your adapter passes the reply through `verification_report` and sends the report back.
4. Biome gives no verdict here: a valid report can still list errors. Your adapter or the AI decides whether the change passes.

## What It Does Not Do

- **No editor access.** It does not open an editor, scan a scene or change your scenes and assets. If your adapter uses plugin preferences, they are saved in the project under `local/biome-mcp/`.
- **Scan details are optional.** A report without `scope` or `complete` is accepted. They are checked only when you send them inside `references`.
- **One small test scene.** The quick start test passes or fails for one reference in one scene. It cannot find a false zero in the rest of your project.
- **No release yet.** This is version 0.1.0, so pin a commit, as in the quick start.
- **Not for general MCP servers.** If yours does not control a game editor, use [FastMCP](https://github.com/PrefectHQ/fastmcp) or the [official Python SDK](https://github.com/modelcontextprotocol/python-sdk).

## Documentation

| Goal | Guide |
|---|---|
| Build an adapter for your engine | [Adapters](docs/adapters.md) |
| Report and test a change | [Verification](docs/verification.md) |
| See recorded examples | [Terminal commands](docs/cli-gallery.md) · [Claude Code on sample reports](docs/claude-code.md) |
| Work on this library | [Maintainer notes](AI/README.md) |

## Contributing

You need Git and uv 0.5.22 or later. The tests need no game editor:

```sh
git clone https://github.com/german-krasnikov/biome-game-engine-core-mcp.git
cd biome-game-engine-core-mcp
uv run --locked --extra dev pytest tests -q
```

CI runs the tests on Python 3.11 and 3.12, on Ubuntu and macOS. Changes to the shared contracts in `dsl/` also need a private compiler, so maintainers run those checks.

## More from Biome

| Repository | What it does |
|---|---|
| [unity-biome-mcp](https://github.com/german-krasnikov/unity-biome-mcp) | Edit and playtest an open Unity project from an AI client, a terminal or a chat in the editor |
| [biome-godot-mcp](https://github.com/german-krasnikov/biome-godot-mcp) | Inspect and edit an open Godot .NET scene from a terminal |
| [biome-unreal-mcp](https://github.com/german-krasnikov/biome-unreal-mcp) | Experimental Unreal Engine 5 editor bridge |
| [biome-cocos-mcp](https://github.com/german-krasnikov/biome-cocos-mcp) | Edit Cocos Creator scenes and assets from an MCP client or a terminal |
| [biome-libgdx-mcp](https://github.com/german-krasnikov/biome-libgdx-mcp) | Inspect and edit a running libGDX desktop game |
| [biome-mcp](https://github.com/german-krasnikov/biome-mcp) | The Python framework under these servers |

## License

[MIT](LICENSE)

# Biome editor contracts

Verify game-editor changes without mistaking incomplete scans or idle compilers for success.

## Watch the recorded examples

These requests apply the shared verification contracts to repeatable editor-report fixtures. No game editor is opened for these cases.

**Claude Code** · Five short developer requests and the results observed in real tool runs.

![Replay of five developer requests and their observed results.](docs/assets/claude-code-terminal.svg)

**Claude Desktop-style replay** · An illustrative conversation using the same observed results, not a recorded Desktop or native MCP session.

![Illustrative Claude Desktop conversations showing the same requests and outcomes.](docs/assets/readme-mcp.svg)

**System shell walkthrough** · Cocos provides one-shot CLI commands, not a built-in REPL.

![Animated terminal showing the commands and recorded output for five tasks.](docs/assets/readme-cli.svg)

[Read the Claude Code commands and outputs](docs/claude-code.md).

[Read the copyable commands and results](docs/cli-gallery.md) · [Documentation](https://german-krasnikov.github.io/biome-game-engine-core-mcp/)

<details>
<summary>How to reproduce the replay</summary>

Ask the questions in the capture page. To reproduce the results from Desktop, use a separately configured fixture connector or attach the recorded evidence. The illustration does not imply a built-in Desktop integration.

</details>

## First result from a terminal

The package shares scene and editor interfaces, tool registration, and verification rules across adapters. The adapter owns the native editor plugin, transport, and executable.

The contracts package does not install a standalone CLI. [Cocos MCP](https://github.com/german-krasnikov/biome-cocos-mcp) consumes these contracts and ships its own CLI. With Git, Python 3.11 or later and [uv](https://docs.astral.sh/uv/), inspect its verification command.

<details>
<summary>Get the Cocos adapter</summary>

```sh
git clone https://github.com/german-krasnikov/biome-cocos-mcp.git
cd biome-cocos-mcp
```

</details>

From the Cocos adapter checkout:

```sh
uv run --project server --locked --no-dev cocos-mcp describe verify_after_change
```

```text
verify_after_change() [RO]
Check active-scene asset references and Creator’s latest observed compilation status.
```

The read-only marker and description come from the adapter's catalog. The command above does not connect to Creator or run verification. The Python example below shows what an adapter can report after an actual check.

## Try a verification report

After installation, run this script in the project environment. It checks a report from a sample editor scan and prints the compile state and number of missing references. This example works without opening a game engine.

<details>
<summary>View the in-process Python example</summary>

```python
from biome_editor.interfaces.verify import verification_compile_state, verification_report

report = verification_report({
    "compilation": {"state": "idle", "errors": 0},
    "references": {"errors": 1, "missing_refs": 1, "scope": "scene", "complete": True},
})
print(verification_compile_state(report), report["references"]["missing_refs"])
# idle 1
```

</details>

The example shows why the two observations travel together: the compiler was idle while the scan found a broken reference. An adapter can return its native details alongside these common fields. See the [verification contract](src/biome_editor/interfaces/verify.py) and [fixture checks](src/biome_editor/reference_examples.py).

## Install from source

Use Git, Python 3.11+ and [uv](https://docs.astral.sh/uv/). The distribution name is `biome-editor-core`, and the import is `biome_editor`. Installation resolves a pinned Git revision of the shared [biome-mcp framework](https://github.com/german-krasnikov/biome-mcp).

```sh
git clone https://github.com/german-krasnikov/biome-game-engine-core-mcp.git
cd biome-game-engine-core-mcp
uv sync --locked
```

Save the snippet as `example.py` and run `uv run --locked python example.py`. If you want to operate an editor, install an engine adapter instead: [Cocos Creator](https://github.com/german-krasnikov/biome-cocos-mcp), [Godot](https://github.com/german-krasnikov/biome-godot-mcp), [libGDX](https://github.com/german-krasnikov/biome-libgdx-mcp), [Unity](https://github.com/german-krasnikov/unity-biome-mcp) or [Unreal](https://github.com/german-krasnikov/biome-unreal-mcp). Each repository documents its supported engine and release status.

## Interfaces for adapter authors

Implement the interfaces for operations your engine supports. The [Python interfaces](src/biome_editor/interfaces) define signatures, and the [shared contract declarations](dsl/contracts.biome) record common behavior. The table groups representative methods for navigation.

| Interface | Methods |
|---|---|
| `ISceneGraph` | get_tree, find_nodes, create_node, delete_node, instance_scene, open_scene, save_scene |
| `IPropertySystem` | get_properties, set_property |
| `IAssetManager` | list_assets, get_asset_info |
| `IConsoleLog` | get_logs, mark, get_since |
| `IViewportCapture` | screenshot, screenshot_game |
| `ICompileSystem` | get_errors, is_compiling, sync |
| `IPlayMode` | enter, exit, is_playing, get_state |
| `ISignalSystem` | list_signals, connect_signal, disconnect_signal, get_connections |
| `INodeOps` | rename, reparent, duplicate, describe, call_method |
| `IFilesystem` | read_file, write_file, list_dir, search_files |
| `IProjectSettings` | get_setting, set_setting |
| `IEditorOps` | undo, get_selection, select_node, describe_class |
| `ITransformSystem` | set_transform, get_spatial_context |
| `IMaterialSystem` | create_material, get_material, set_property, assign, list_properties |
| `IAnimationSystem` | list, get, play, stop, set_property |
| `IVFXSystem` | get, set_property, play, stop |
| `ITimelineSystem` | list_tracks, add_track, set_keyframe, get_keyframes, remove_track, play, stop |
| `IEditorBridge` | connect, disconnect, send, connected, status |
| `IEditorSettings` | get/set port, security, tool enable/disable, presets |
| `IBatchSystem` | execute_batch |
| `IVerifySystem` | validate_references, scan_scene, verify_after_change |
| `ITestingSystem` | run_tests, get_test_run |
| `IPlugin` / `IPluginConfig` / `IPluginHost` | Plugin lifecycle (infrastructure) |

## Utilities

- `errors.py` — `EditorUnavailableError`, `CommandTimeoutError`, `ProtocolError`
- `port_resolver.py` — port validation, free port discovery, backoff
- `status_model.py` — `State`, `SubState`, `StatusColor`, `StatusModel`
- `sync_protocol.py` — `SyncState`, `SyncStatus`, parse/check helpers
- `tool_schema.py` — `ToolEffect`, `ArgSchema`, `ToolSchema`

## Engine server registration

Use `biome_editor.engine_profile.create_engine_server` with the generated catalog
and the selected `compact` profile. Register the engine tools, then call
`register_engine_surface(server, batch=...)` to publish discovery and the
native batch skill. Namespace guides and catalog resources use the caller's
visible tools. The same batch skill can be supplied to the engine CLI.

`biome_editor.plugins.register_domains` publishes trusted generated command
registrars from a `PluginHost`. Plugin preferences stay scoped to the namespace
in the editor project's `local/biome-mcp/plugins.sqlite3`.

At the tool boundary, `biome_editor.engine_response.mcp_tool_result(reply)`
preserves editor text and raises an MCP error on a failed wire response. Use
`structured=True` for native tree or page responses that return objects.

## Shared DSL constructs

`dsl/biome.project` pins the local compiler for this construct library. Engine projects render the shared TOOL and CONST templates into their own sources. Runtime installation works without the compiler. To change the DSL you need access to the separate biome-dsl repository and a built compiler at the revision pinned in the manifest. Use its CLI to check the construct lock, execute the examples, and compare the declarations in `dsl/contracts.biome` against the Python interfaces. The project check compares the generated artifacts. After an intentional change to the locked constructs, run `node "$CLI" lock update --project dsl` and review the lock diff before repeating the checks.

### Post-change verification

`verify_after_change` must observe compilation and check references in the
editor. A compile-only result does not satisfy the contract. For new adapters,
return `compilation` with a `state` of `idle`, `compiling`, `succeeded`,
`failed`, or `unavailable`. Include its error count when observed. Return
`references` with an `errors` count, an explicit `scope`, and `complete`
indicating whether the check covered that scope. Include `missing_refs` when
you have a distinct count. The total includes missing references.

`verification_report` validates the observations without changing the wire
shape. Older Cocos, libGDX, and Unreal reports retain their original nesting,
status fields, and engine-specific details. `verification_compile_state`
exposes just the shared compile state. Neither an idle compiler nor an
incomplete scan proves a pass. Report unavailable compilation explicitly and
never substitute a zero count for a reference check that did not run.

Use `check_verification_example` to check an isolated live and deleted
reference against an independently expected compile state. Set
`require_missing_refs=True` when the adapter promises a missing-reference
count. Partially observed reports are valid observations, not proof of full
coverage.

```sh
CLI=../biome-dsl/implementations/typescript/packages/biome/src/bin.mjs
node "$CLI" lock check --project dsl
node "$CLI" generate --check --project dsl
```

## Tests

```bash
uv run --locked --extra dev pytest tests -q
```

## Public tool names

`dsl/public-names.core-data` defines shared capabilities and the cutover of engine-specific public names. Use one verb and an explicit target for each operation. Each engine keeps its argument schema, effect, addressing, and transaction rules. For example, Unreal world transforms and local node transforms have separate names. An engine-specific capability with a different observable result may keep its own name.

Each product checks its full generated declarations with `biome_editor.public_names.validate_public_catalog(engine, names)`. The contract accepts additional product-specific tools and rejects missing capabilities, duplicate entries and retired names. Validate user-supplied batch commands at the public boundary before translating names to any private transport commands. Runtime permissions and client profiles still control which declared tools a caller sees.

## License

Licensed under the [MIT License](LICENSE).

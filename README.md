# biome-game-engine-core-mcp

Engine-agnostic ABCs for Biome MCP editor integrations. Shared interface contracts
implemented by [Unity](https://github.com/german-krasnikov/unity-biome-mcp),
[Godot](https://github.com/german-krasnikov/biome-godot-mcp), and
[Unreal](https://github.com/german-krasnikov/biome-unreal-mcp).

## 25 ABCs

| Interface | Methods | Consumers |
|---|---|---|
| `ISceneGraph` | get_tree, find_nodes, create_node, delete_node, instance_scene, open_scene, save_scene | Unity, Godot, UE |
| `IPropertySystem` | get_properties, set_property | Unity, Godot, UE |
| `IAssetManager` | list_assets, get_asset_info | Godot, UE |
| `IConsoleLog` | get_logs, mark, get_since | Unity, Godot, UE |
| `IViewportCapture` | screenshot, screenshot_game | Unity, Godot, UE |
| `ICompileSystem` | get_errors, is_compiling, sync | Unity, Godot, UE |
| `IPlayMode` | enter, exit, is_playing, get_state | Unity, Godot, UE |
| `ISignalSystem` | list_signals, connect_signal, disconnect_signal, get_connections | Unity, Godot, UE |
| `INodeOps` | rename, reparent, duplicate, describe, call_method | Unity, Godot, UE |
| `IFilesystem` | read_file, write_file, list_dir, search_files | Unity, Godot, UE |
| `IProjectSettings` | get_setting, set_setting | Unity, Godot, UE |
| `IEditorOps` | undo, get_selection, select_node, describe_class | Unity, Godot, UE |
| `ITransformSystem` | set_transform, get_spatial_context | Unity, Godot, UE |
| `IMaterialSystem` | create_material, get_material, set_property, assign, list_properties | Unity, Godot, UE |
| `IAnimationSystem` | list, get, play, stop, set_property | Unity, Godot, UE |
| `IVFXSystem` | get, set_property, play, stop | Unity, Godot, UE |
| `ITimelineSystem` | list_tracks, add_track, set_keyframe, get_keyframes, remove_track, play, stop | Unity, Godot, UE |
| `IEditorBridge` | connect, disconnect, send, connected, status | UE |
| `IEditorSettings` | get/set port, security, tool enable/disable, presets | Godot |
| `IBatchSystem` | execute_batch | Unity, Godot, UE |
| `IVerifySystem` | validate_references, scan_scene, verify_after_change | Unity, Godot, UE |
| `ITestingSystem` | run_tests, get_test_run | Unity, Godot, UE |
| `IPlugin` / `IPluginConfig` / `IPluginHost` | Plugin lifecycle (infrastructure) | — |

## Utilities

- `errors.py` — `EditorUnavailableError`, `CommandTimeoutError`, `ProtocolError`
- `port_resolver.py` — port validation, free port discovery, backoff
- `status_model.py` — `State`, `SubState`, `StatusColor`, `StatusModel`
- `sync_protocol.py` — `SyncState`, `SyncStatus`, parse/check helpers
- `tool_schema.py` — `ToolEffect`, `ArgSchema`, `ToolSchema`

## Install

Engine adapters depend on `biome-editor-core` at runtime. It installs the pinned
`biome-mcp` framework and its FastMCP runtime.

```bash
pip install -e .
```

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

`dsl/biome.project` pins the local compiler for this construct library. Engine projects render the shared TOOL and CONST templates into their own sources. Use the CLI from a compiler checkout at the pinned revision to check the construct lock, execute the examples, and compare the declarations in `dsl/contracts.biome` against the Python interfaces. The project check writes no generated files.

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
node "$CLI" lock update --project dsl
node "$CLI" lock check --project dsl
node "$CLI" generate --check --project dsl
```

## Tests

```bash
uv run --locked --extra dev pytest tests -q
```

## Related Projects

- [biome-mcp](https://github.com/german-krasnikov/biome-mcp) — shared MCP/CLI framework
- [unity-biome-mcp](https://github.com/german-krasnikov/unity-biome-mcp) — Unity (110 tools)
- [biome-godot-mcp](https://github.com/german-krasnikov/biome-godot-mcp) — Godot (126 tools)
- [biome-unreal-mcp](https://github.com/german-krasnikov/biome-unreal-mcp) — Unreal (107 tools)

### Public tool names

`dsl/public-names.core-data` defines shared capabilities and the cutover of engine-specific public names. Use one verb and an explicit target for each operation. Each engine keeps its argument schema, effect, addressing, and transaction rules. For example, Unreal world transforms and local node transforms have separate names. An engine-specific capability with a different observable result may keep its own name.

Each product checks its full generated declarations with `biome_editor.public_names.validate_public_catalog(engine, names)`. The contract accepts additional product-specific tools and rejects missing capabilities, duplicate entries and retired names. Validate user-supplied batch commands at the public boundary before translating names to any private transport commands. Runtime permissions and client profiles still control which declared tools a caller sees.

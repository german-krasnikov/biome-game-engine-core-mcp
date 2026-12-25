# Architecture

Setup, gates and dependants are in [README.md](README.md).

## Layers

```text
AI client or CLI
  -> adapter process: its tools + biome_editor + biome-mcp (FastMCP)
       -> the adapter's own connection (an IEditorBridge or equivalent)
            -> editor or runtime plugin
```

This package opens no editor connection. Its only socket code is the free-port bind probe in [port_resolver.py](../src/biome_editor/port_resolver.py). The adapter owns discovery inputs, process and project identity, the live connection and every observation. Generic MCP, CLI and batch mechanics live in [biome-mcp](https://github.com/german-krasnikov/biome-mcp).

## Startup path

1. `create_engine_server(name, catalog=..., compact=...)` in [engine_profile.py](../src/biome_editor/engine_profile.py) normalizes the catalog and returns an `AgentMCP`. Unknown tool arguments are rejected by default.
2. The adapter registers tools with `@server.tool`, or `register_domains` in [plugins.py](../src/biome_editor/plugins.py).
3. `register_engine_surface(server, batch=...)` publishes the batch skill, the `batch_guide` and `namespace_guide` prompts and the `biome://` resources. With `compact=True` the client lists only `discover_tools`, `tool_help`, `read_game_tool` and `edit_game_tool`.

Keep this order. Guides and discovery are computed per request and show only registered tools that are also in `server.catalog` and visible to the caller.

## One request

| Step | Owner |
|---|---|
| Client calls a tool; arguments are validated | `biome-mcp` and FastMCP, configured by `engine_profile.py` |
| Tool sends a command to the editor | Adapter |
| Editor reads the scene and compiler state | Adapter's plugin |
| Wire reply becomes text, a structured result or `ToolError` | Adapter, optionally with `mcp_tool_result` |
| Report is validated | Adapter, only if it calls `verification_report` |
| Pass or fail | Adapter or AI. Never this package |

## Verification contract

[interfaces/verify.py](../src/biome_editor/interfaces/verify.py) accepts a dict or its JSON string. A report has two halves, and both are required.

**References.** A `references` key selects the nested shape; otherwise the shape is flat.

- Nested: `references.errors` is required. `missing_refs`, `complete` (bool) and `scope` (non-empty string) are checked when present.
- Flat: top-level `missing_refs` and `errors` are required.
- Counts are non-negative integers, not booleans, with `missing_refs <= errors`. Extra keys are kept.

**Compilation**, first match wins:

1. `compilation.state`: `idle`, `compiling`, `succeeded`, `failed` or `unavailable`; optional `errors` count.
2. `compile` as `"idle"` or `"in_progress"`: flat shape only.
3. `compile` as an object with boolean `compiling` and `observed` and an `errors` count: compiling gives `compiling`, else errors give `failed`, else observed gives `idle`, else `unavailable`.

`verification_report` returns the decoded report unchanged (the same object for a dict). `verification_compile_state` returns only the state. Failed, pending and unavailable states are valid evidence, not exceptions. `reference_report` and `reference_counts` validate the counts alone.

[reference_examples.py](../src/biome_editor/reference_examples.py) is the adapter conformance check for an isolated scene with one reference: `live_target` (0 missing, 0 errors) and `deleted_target` (1 missing, 1 error). `check_verification_example` compares `errors`, the compile state, and `missing_refs` when present or when `require_missing_refs=True`. `check_reference_example(case, response)` compares the two counts only.

## Module map

`src/biome_editor/`:

| Module | Owns | Tests |
|---|---|---|
| `__init__.py` | Top-level exports and `__version__` | [test_interfaces.py](../tests/test_interfaces.py) |
| `interfaces/` | 25 abstract classes; `verify.py` also holds the validators | [test_interfaces.py](../tests/test_interfaces.py), [test_batch_verify_testing.py](../tests/test_batch_verify_testing.py), [test_material_anim_vfx_timeline.py](../tests/test_material_anim_vfx_timeline.py), [test_verification_contract.py](../tests/test_verification_contract.py) (`verify.py`), [test_settings_status_plugin.py](../tests/test_settings_status_plugin.py) (settings, plugin host) |
| `engine_profile.py` | `normalize_catalog`, `create_engine_server`, `register_engine_surface` | [test_engine_profile.py](../tests/test_engine_profile.py) |
| `plugins.py` | `PluginHost`, `CatalogPlugin`, `PluginConfig`, `register_domains` | [test_engine_plugins.py](../tests/test_engine_plugins.py), [test_plugin_discovery.py](../tests/test_plugin_discovery.py) |
| `engine_response.py` | `mcp_tool_result` | [test_engine_response.py](../tests/test_engine_response.py) |
| `public_names.py`, `public_names.json` | `public_vocabulary`, `validate_public_catalog`; the JSON is generated | [test_public_names.py](../tests/test_public_names.py) |
| `reference_examples.py`, `reference_examples.json` | Conformance expectations | [test_verification_contract.py](../tests/test_verification_contract.py), [test_batch_verify_testing.py](../tests/test_batch_verify_testing.py) |
| `errors.py` | `EditorUnavailableError`, `CommandTimeoutError`, `ProtocolError` | [test_interfaces.py](../tests/test_interfaces.py) |
| `port_resolver.py` | Port choice (env, settings, cache JSON, default), bind probe, backoff | [test_port_resolver.py](../tests/test_port_resolver.py) |
| `sync_protocol.py` | Parsing of sync acknowledgements | [test_sync_protocol.py](../tests/test_sync_protocol.py) |
| `status_model.py` | Status bar states and labels | [test_settings_status_plugin.py](../tests/test_settings_status_plugin.py) |
| `tool_schema.py` | `ToolSchema`, `ArgSchema`, `ToolEffect` data types | [test_tool_schema.py](../tests/test_tool_schema.py) |

`IBatchSystem`, `IVerifySystem`, `ITestingSystem` and the two console sentinels import from `biome_editor.interfaces`, not from `biome_editor`.

`dsl/`:

| File | Role |
|---|---|
| `biome.project`, `project.lock` | Compiler pin, `GENERATE` steps, construct lock |
| `constructs/` | The `TOOL`, `CONST` (wire constants, in `tool.construct`) and `CONTRACT_CONST` constructs, with examples; engine projects reuse them |
| `contracts.biome` | Console sentinels, reference schema, compile states, report examples |
| `public-names.core-data` | One `OP` record per capability: `true` or the retired name for each engine |
| `check-contracts.mjs`, `check_contract_runtime.py` | Compare `contracts.biome` with the runtime |
| `generate_public_names.py` | Writes or checks `public_names.json` |
| `product_codegen.py`, `read-tool-catalog.mjs` | Toolchain pin check (compares the files of the tool, not `HEAD`), emit, locks and catalog reading for adapter generators |
| `forward_codegen.py` | Python registrations for forwarded tools; [test_forward_codegen.py](../tests/test_forward_codegen.py) |

The comments in `contracts.biome` about screenshots and port files are enforced by nothing here. `IViewportCapture` returns PNG bytes, and `port_resolver.py` does not read port files.

## Invariants

- A verification report carries compile evidence and a reference check, and native fields come back unchanged.
- An unobserved compiler in the legacy `compile` object is `unavailable`, never `idle`.
- Validate a full catalog with `validate_public_catalog` before profile, scope or permission filtering. It is not dispatch authorization, and nothing here calls it for you.
- Every adapter tool is in `server.catalog`. An entry needs `category`, `effect` and `summary`; `args` defaults to none. Guides read those three per request, so a missing key fails there, not at startup. `register_domains` adds entries for extra plugin tools; a tool added with `@server.tool` and no entry stays callable by name but is missing from discovery and guides, and the compact gateway tools refuse it.
- `import biome_editor` and `biome_editor.interfaces` load no third-party package. Only `engine_profile`, `engine_response` and `plugins` import `biome-mcp` or FastMCP. `test_import_biome_editor_no_external_deps` cannot detect a break.

## Failure behaviour

| Situation | Result |
|---|---|
| Missing observation, bad count, unknown state, invalid JSON | `ValueError`. A compile-only report gets the message about reference counts |
| Conformance example does not match | `AssertionError` |
| Wire reply with boolean `ok: false` plus `data`, `err` or nothing but `id`/`op_id` | `ToolError` |
| Unknown tool argument | `ToolError` |
| Duplicate, retired or missing public name; unknown engine | `ValueError` |
| Duplicate catalog argument, non-boolean `required`, bool default other than `true` or `false` | `ValueError` |
| A plugin raises or two plugins clash | `PluginHost` drops that plugin's commands and records it; `register_domains` then raises `RuntimeError`, as it does for a missing catalog tool |
| Extra plugin tool named like a compact gateway tool | `ValueError` |
| `host.tool()` outside `register_all` | `RuntimeError` |
| `PluginConfig.set_*` with the wrong type, or `NaN` | `TypeError`, `ValueError` |

## Traps

- `{"compilation": {"state": "idle", "errors": 5}}` with a references half is accepted as `idle`: the canonical state is trusted.
- `mcp_tool_result` passes any reply that is not that envelope through as success, and turns a non-string payload into Python `str()`.
- `parse_sync_ack` returns `READY` for any non-empty text it does not recognize, for example `garbage` or `error: editor crashed`. Do not use it as a safety check.
- `CatalogPlugin` reads `bridge.project_path`, which `IEditorBridge` does not declare. A bridge without it raises `AttributeError`.
- `PluginConfig` stores preferences in `<project>/local/biome-mcp/plugins.sqlite3`; even a read creates the file.
- Passing `schema_hooks` to `create_engine_server` replaces the default title stripping and closed-schema hooks.
- `find_free_port` can return a port outside the range and releases it before you bind. `resolve_port` raises `AttributeError` for cache JSON that is a list.

## Extension points

| Change | Steps |
|---|---|
| New or renamed public name | Edit `public-names.core-data` (`true` for a new name; on a rename, the old name), regenerate, run `generate --check`. Each engine key is a requirement: once an adapter moves its pin, Unity fails at server start (by default), Cocos, libGDX and Roblox fail their tests and Construct 3 fails generation until the tool matches. `retired_public_names` in `product_codegen.py` gives adapters the migration map |
| Change what a report may contain | `verify.py`; accept and reject cases in `tests/test_verification_contract.py`; the same cases in `contracts.biome` and `check_contract_runtime.py`, which pytest does not run; `reference_examples.json` if counts change; the text in `README.md`, `docs/verification.md`, `docs/index.md`, this file and the gallery scripts with their recorded output. Unity validates at runtime, so a stricter rule can reject its reports once it moves the pin |
| New engine | Add it to `ENGINES` in `generate_public_names.py`, add its keys to `OP` records, regenerate |
| New compile state | `_COMPILATION_STATES` in `verify.py` and `VERIFY_COMPILATION_STATES` in `contracts.biome`; a case in `tests/test_verification_contract.py`; the state lists in `docs/verification.md` and in this file |
| New report example | A `VERIFY_AFTER_CHANGE_*` constant in `contracts.biome`. Only the private DSL check runs it, so add the same case to `tests/test_verification_contract.py` |
| Other shared constant | Also handle it in `check_contract_runtime.py`, which rejects unknown constants |
| New interface or method | Add it under `interfaces/`, export it in `interfaces/__init__.py` (and in `biome_editor/__init__.py` for a top-level name), add instantiation tests, update the table in `docs/adapters.md`. For a new class, also update the count 25 in `README.md`, `docs/adapters.md` and this file. A new abstract method breaks every implementer once it gets the change: Unity at startup, the Cocos and libGDX coverage tests until a tool claims it (a new abstract class too), Godot and Unreal on their next CI run if they implement that interface |
| Move the `biome-mcp` revision | Change it in `pyproject.toml`, run `uv lock`, run the tests (`test_engine_profile.py`, `test_engine_plugins.py` and `test_plugin_discovery.py` cover the framework calls). If the FastMCP version changed, update it in `README.md` |
| New engine tools | In the adapter: catalog entry plus registration, or an `IPlugin` through `register_domains` |

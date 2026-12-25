# Build an adapter

## Choose the right layer

| Layer | Owns |
|---|---|
| [Biome MCP](https://german-krasnikov.github.io/biome-mcp/) | Generic MCP discovery, tool dispatch, CLI and batch mechanics |
| Biome Editor Contracts | Shared interfaces, public names, verification rules and engine server registration |
| Engine adapter | Native editor or runtime plugin, connection, supported operations and executable |

## Pick your interfaces

Implement the [interfaces](https://github.com/german-krasnikov/biome-game-engine-core-mcp/tree/master/src/biome_editor/interfaces) for operations the engine supports. An adapter can return native details alongside canonical observations, but should not claim support for checks it cannot run.

Import the interfaces from `biome_editor.interfaces`. The table lists 25 abstract classes.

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
| `IMaterialSystem` | create_material, get_material, set_material_property, assign_material, list_material_properties |
| `IAnimationSystem` | list_animations, get_animation, play_animation, stop_animation, set_animation_property |
| `IVFXSystem` | get_particle_system, set_particle_property, play_particles, stop_particles |
| `ITimelineSystem` | list_tracks, add_track, set_keyframe, get_keyframes, remove_track, play_timeline, stop_timeline |
| `IEditorBridge` | connect, disconnect, send, connected, status, transport_status |
| `IEditorSettings` | get/set port and security level, tool enable/disable, tool names and categories, presets |
| `IBatchSystem` | execute_batch |
| `IVerifySystem` | validate_references, scan_scene, verify_after_change |
| `ITestingSystem` | run_tests, get_test_run |
| `IPlugin`, `IPluginConfig`, `IPluginHost` | Plugin lifecycle and preferences |

## Register tools

1. Generate or supply the engine catalog and validate its public names with `biome_editor.public_names.validate_public_catalog(engine, names)`.
2. Call `biome_editor.engine_profile.create_engine_server(name, catalog=..., compact=...)` and register the native tools on the returned server.
3. Call `register_engine_surface(server, batch=...)` to expose discovery and the installed batch guide.
4. Use `biome_editor.engine_response.mcp_tool_result(reply)` at the MCP boundary. Pass `structured=True` for native tree or page responses that return objects.

`validate_public_catalog` accepts your additional tool names. It rejects missing shared names, duplicates and retired names. It knows the engines listed in the public-name contract.

To register whole groups of generated commands, use `biome_editor.plugins.register_domains`. It raises `RuntimeError` if a plugin fails or a catalog tool is missing. Plugins are trusted code. Their preferences are stored in the editor project, in `local/biome-mcp/plugins.sqlite3`.

The catalog and namespace guides show only tools visible to the caller. Tool permission and native connection policy are separate from public-name validation. See [the registration API](https://github.com/german-krasnikov/biome-game-engine-core-mcp/blob/master/src/biome_editor/engine_profile.py) and [the public-name contract](https://github.com/german-krasnikov/biome-game-engine-core-mcp/blob/master/dsl/public-names.core-data).

### Start with a small server

This server has one tool. It returns typed values, so you can run it before your editor plugin exists. Set up a project with step 1 of the [quick start](https://github.com/german-krasnikov/biome-game-engine-core-mcp#quick-start), then save this as `server.py`:

```python
from biome_editor.engine_profile import create_engine_server, register_engine_surface
from biome_editor.interfaces.verify import verification_report

catalog = {
    "verify_after_change": {
        "category": "VERIFY",
        "summary": "Compiler state and reference check",
        "effect": "RO",
        "args": {},
    },
}
server = create_engine_server("my-engine", catalog=catalog)


@server.tool
def verify_after_change() -> dict:
    # Later: ask your editor. These values are typed by hand.
    return verification_report({
        "compilation": {"state": "idle"},
        "references": {"errors": 1},
    })


register_engine_surface(server)

if __name__ == "__main__":
    server.run()
```

Save a client as `client.py`. It starts the server over stdio and calls the tool:

```python
import asyncio

from fastmcp import Client


async def main():
    async with Client("server.py") as client:
        print([tool.name for tool in await client.list_tools()])
        print((await client.call_tool("verify_after_change")).data)


asyncio.run(main())
```

```sh
uv run python client.py
```

FastMCP prints its startup messages. Between them you see the tool and its report:

```text
['verify_after_change']
{'compilation': {'state': 'idle'}, 'references': {'errors': 1}}
```

Next, replace the typed values with a call to your editor.

## Check generated contracts

This step is for maintainers: the Biome DSL compiler is in a private repository. You do not need it to build an adapter.

Build the sibling Biome DSL checkout at the revision pinned in [dsl/biome.project](https://github.com/german-krasnikov/biome-game-engine-core-mcp/blob/master/dsl/biome.project). Then run from this repository:

```sh
CLI=../biome-dsl/implementations/typescript/packages/biome/src/bin.mjs
node "$CLI" lock check --project dsl
node "$CLI" generate --check --project dsl
uv run --locked --extra dev pytest tests -q
```

The Python package works without the compiler. If you change a locked construct intentionally, use `node "$CLI" lock update --project dsl` and review the diff before repeating the checks.

## Preview this site

```sh
uvx --from mkdocs==1.6.1 mkdocs build --strict
uvx --from mkdocs==1.6.1 mkdocs serve
```

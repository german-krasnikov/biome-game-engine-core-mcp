# Maintainer map

The package owns shared engine operation contracts. The adapter owns the editor or game connection and provides native observations. Generic MCP and CLI behavior is maintained in [Biome MCP](https://github.com/german-krasnikov/biome-mcp).

- [dsl/contracts.biome](../dsl/contracts.biome) specifies shared behavior. Keep the [Python interfaces](../src/biome_editor/interfaces) and contract checks in agreement.
- [dsl/public-names.core-data](../dsl/public-names.core-data) is the source of the generated public-name registry. Update it before regenerating Python package data. Adapters validate the generated public catalog before dispatch translates names to private commands.
- [interfaces/verify.py](../src/biome_editor/interfaces/verify.py) validates native verification reports. Keep actual observations separate from inferred success and preserve compatibility with the native response shape.
- [engine_profile.py](../src/biome_editor/engine_profile.py) normalizes generated catalogs and registers profiles. [plugins.py](../src/biome_editor/plugins.py) registers trusted adapter command domains.
- The [README](../README.md#shared-dsl-constructs) documents the pinned compiler and lock checks. Use `uv run --locked --extra dev pytest tests -q` for runtime checks.

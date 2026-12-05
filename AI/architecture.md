# Maintainer map

The package owns shared engine operation contracts. The adapter owns the editor or game connection and provides native observations. Generic MCP and CLI behavior is maintained in [Biome MCP](https://github.com/german-krasnikov/biome-mcp).

- [dsl/contracts.biome](../dsl/contracts.biome) specifies shared behavior. Keep the [Python interfaces](../src/biome_editor/interfaces) and contract checks in agreement.
- [dsl/public-names.core-data](../dsl/public-names.core-data) is the source of the generated public-name registry. Update it before regenerating Python package data. Adapters validate the generated public catalog before dispatch translates names to private commands.
- [interfaces/verify.py](../src/biome_editor/interfaces/verify.py) validates native verification reports. Keep actual observations separate from inferred success and preserve compatibility with the native response shape.
- [engine_profile.py](../src/biome_editor/engine_profile.py) normalizes generated catalogs. Call `create_engine_server`, register the adapter's own handlers, then call `register_engine_surface` to publish discovery, the native skill, and its prompt and resource alternatives. [plugins.py](../src/biome_editor/plugins.py) registers trusted adapter command domains.
- [public_names.py](../src/biome_editor/public_names.py) checks full product declarations for missing canonical names, retired names, and duplicates. It accepts additional engine-specific names. Validate before applying profile, scope or permission filtering. A catalog validator is not dispatch authorization.
- [engine_response.py](../src/biome_editor/engine_response.py) projects native responses into text or structured MCP results. It does not supply missing editor observations. [port_resolver.py](../src/biome_editor/port_resolver.py) supplies candidate-selection and backoff helpers. The adapter owns discovery inputs, its process and project identity checks, and its live connection.

For shared behavior changes, add independent examples to the contract and run adapter checks against actual observations. In particular, keep the native verification report available as evidence and do not treat successful serialization, an idle compiler or an incomplete reference scan as proof of a successful edit.
- The [README](../README.md#shared-dsl-constructs) documents the pinned compiler and lock checks. Use `uv run --locked --extra dev pytest tests -q` for runtime checks.

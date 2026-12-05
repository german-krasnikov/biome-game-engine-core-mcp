# Verify a change

A defensible editor report combines the compiler state with the scope and outcome of a reference check. Compilation alone does not establish that references are valid.

| Observation | Record |
|---|---|
| Compilation | `state` is one of `idle`, `compiling`, `succeeded`, `failed` or `unavailable`. Include the compiler error count when observed. |
| References | Include `errors`, explicit `scope` and `complete`. Count missing references within the error total. When tracked separately, also return `missing_refs`. |

Use `biome_editor.interfaces.verify.verification_report` to validate the observations without changing the engine’s wire shape. Use `verification_compile_state` only when you need the compile observation itself. Never convert an unavailable or incomplete check into evidence of zero errors.

For adapter conformance, use `check_verification_example` to check the live and deleted references in an isolated fixture and independently establish the expected compile state. Set `require_missing_refs=True` when the adapter promises a missing-reference count. See [the contract code](https://github.com/german-krasnikov/biome-game-engine-core-mcp/blob/master/src/biome_editor/interfaces/verify.py) and [reference examples](https://github.com/german-krasnikov/biome-game-engine-core-mcp/blob/master/src/biome_editor/reference_examples.py).

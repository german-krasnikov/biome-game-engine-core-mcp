# Verify a change

A defensible editor report combines the compiler state with the scope and outcome of a reference check. Compilation alone does not establish that references are valid.

| Observation | Record |
|---|---|
| Compilation | `state` is one of `idle`, `compiling`, `succeeded`, `failed` or `unavailable`. Include the compiler error count when observed. |
| References | Include `errors`. Also report `scope` and `complete`, so that a reader knows what the scan covered. Count missing references within the error total. When tracked separately, also return `missing_refs`. |

`scope` and `complete` are not required. When you send them inside `references`, the library checks that `scope` is a nonempty string and `complete` is a boolean. A report with `complete: False` is accepted and keeps that mark.

Use `biome_editor.interfaces.verify.verification_report` to validate the observations without changing the engine’s wire shape. Use `verification_compile_state` only when you need the compile observation itself. Never convert an unavailable or incomplete check into evidence of zero errors.

For adapter conformance, use `check_verification_example` to check a live and a broken reference in an isolated fixture and independently establish the expected compile state. Set `require_missing_refs=True` when the adapter promises a missing-reference count. See [the contract code](https://github.com/german-krasnikov/biome-game-engine-core-mcp/blob/master/src/biome_editor/interfaces/verify.py) and [reference examples](https://github.com/german-krasnikov/biome-game-engine-core-mcp/blob/master/src/biome_editor/reference_examples.py).

## Catch a false zero

A scene has one lamp and one reference to it. Delete the lamp, and a correct adapter reports one error. This test fails an adapter that still reports zero.

Set up the project with the [quick start](https://github.com/german-krasnikov/biome-game-engine-core-mcp#quick-start), then save this as `test_verify.py`:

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

Run it:

```sh
uv run pytest -q
```

The report says 0, so the test fails. These are the lines that matter from the pytest output:

```text
AssertionError: deleted_target: expected errors=1, got 0
1 failed
```

Change `"errors": 0` to `"errors": 1` and run it again:

```text
1 passed
```

### What the film shows

This section explains the film on the [start page](https://github.com/german-krasnikov/biome-game-engine-core-mcp#readme).

The lamp is an illustration. The first report is typed by hand and stands in for a wrong adapter; no editor was open. The test output is real, with the traceback, the progress line and the times left out. "Fix the adapter" stands for the edit above, from 0 to 1.

While the lamp is still in place, `errors: 0` is the right answer: the library's `live_target` example expects 0 errors, and `deleted_target` expects 1. At the end the lamp is still gone. The passing test means that the report now tells the truth, not that the scene was repaired.

### Test your own adapter

1. Build a scene with one reference and no other errors.
2. Call `check_verification_example("live_target", report, compile_state="idle")` with your adapter's reply.
3. Delete the target, ask your adapter again and check that reply against `deleted_target`.

Set `compile_state` to the state that you expect, established without your adapter. The check covers this one small scene. It cannot find a false zero in an arbitrary project.

The Unity adapter runs both cases in [its own tests](https://github.com/german-krasnikov/unity-biome-mcp/blob/master/server/tests/test_core_adapters.py), with a fake connection instead of a live editor.

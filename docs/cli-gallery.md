# Five terminal tasks

See how an adapter publishes operations backed by the shared editor contracts. To try the report validation itself, see [the in-process verification example](https://github.com/german-krasnikov/biome-game-engine-core-mcp#try-a-verification-report).

These examples use the **Cocos MCP CLI**, a consumer of the library, because this repository does not ship a standalone CLI. They were recorded on Cocos MCP revision `d8296de` with its locked dependencies. The commands read local discovery data and do not open Creator, query a scene, or execute a tool.

Use Git, Python 3.11 or later and [uv](https://docs.astral.sh/uv/). Run all the commands below from the adapter checkout.

```sh
git clone https://github.com/german-krasnikov/biome-cocos-mcp.git
cd biome-cocos-mcp
```

## 1. Find the combined verification command

Identify the operation that pairs reference and compile observations.

<details>
<summary>Command and recorded output</summary>
<pre><code>uv run --project server --locked --no-dev cocos-mcp describe verify_after_change</code></pre>
<pre><code>verify_after_change() [RO]
Check active-scene asset references and Creator’s latest observed compilation status.</code></pre>
</details>


## 2. Inspect compilation errors

Distinguish a read of the latest errors from a request to refresh assets.

<details>
<summary>Command and recorded output</summary>
<pre><code>uv run --project server --locked --no-dev cocos-mcp describe get_compile_errors</code></pre>
<pre><code>get_compile_errors() [RO]
Read errors reported by the latest Creator script compilation.</code></pre>
</details>


## 3. Find the reference scan

Confirm which scope the adapter declares and how it treats missing references.

<details>
<summary>Command and recorded output</summary>
<pre><code>uv run --project server --locked --no-dev cocos-mcp describe validate_references</code></pre>
<pre><code>validate_references() [RO]
Check project asset references in the active scene and count missing references as errors.</code></pre>
</details>


## 4. Check compilation sync

Read the timeout and see that sync is a write-classified operation.

<details>
<summary>Command and recorded output</summary>
<pre><code>uv run --project server --locked --no-dev cocos-mcp describe sync_compilation</code></pre>
<pre><code>sync_compilation(timeout:float=15.0) [RW]
Refresh project assets and wait for Creator script compilation to settle.</code></pre>
</details>


## 5. Find scene contract checks

Confirm that project-specific scene assertions take a contract object.

<details>
<summary>Command and recorded output</summary>
<pre><code>uv run --project server --locked --no-dev cocos-mcp describe verify_scene_contract</code></pre>
<pre><code>verify_scene_contract(contract:dict) [RO]
Evaluate named node assertions against the active scene.</code></pre>
</details>

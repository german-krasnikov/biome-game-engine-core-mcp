# Claude Code running the CLI

Tasks 1–3 inspect the Cocos adapter’s local catalog. Tasks 4–5 run this repository’s verification library on repeatable report fixtures. No Creator editor was opened, and the contracts package does not install a CLI.

![Replay of five real Claude Code Bash calls and their recorded standard output.](assets/readme-claude-code.svg)

This replay comes from a Claude Code 2.1.337 `-p --output-format stream-json` session, not the illustrative Claude Desktop-style demo. Each Bash invocation and its standard output are reproduced below. Session identifiers, account information, and assistant narration are omitted. Replay timings are edited for readability.

<details>
<summary>Reproduce the session</summary>
<p>Use Git, Python 3.11 or later, and uv. In a temporary parent directory, put this checkout in biome-game-engine-core-mcp/, check out Cocos MCP at 96474e0 in cocos-source/, and start Claude Code from a third, empty sibling directory. The captures use the relative paths shown below.</p>
<p>Sign in to Claude Code. Use print mode with <code>--verbose --output-format stream-json --tools Bash --strict-mcp-config --no-session-persistence</code>. Allow only the five exact commands in the temporary fixture. Ask Claude to issue each command once, as a separate Bash call, then inspect the resulting tool output. The same commands also run directly in a terminal.</p>
</details>

[Download the sanitized Bash and stdout events](assets/claude-code-capture.json).

## 1. Find the combined verification command

<details>
<summary>Recorded Bash command and stdout</summary>
<pre><code>uv run --project ../cocos-source/server --locked --no-dev cocos-mcp describe verify_after_change</code></pre>
<pre><code>verify_after_change() [RO]
Check active-scene asset references and Creator’s latest observed compilation status.</code></pre>
</details>

## 2. Inspect the compilation errors command

<details>
<summary>Recorded Bash command and stdout</summary>
<pre><code>uv run --project ../cocos-source/server --locked --no-dev cocos-mcp describe get_compile_errors</code></pre>
<pre><code>get_compile_errors() [RO]
Read errors reported by the latest Creator script compilation.</code></pre>
</details>

## 3. Find the reference scan

<details>
<summary>Recorded Bash command and stdout</summary>
<pre><code>uv run --project ../cocos-source/server --locked --no-dev cocos-mcp describe validate_references</code></pre>
<pre><code>validate_references() [RO]
Check project asset references in the active scene and count missing references as errors.</code></pre>
</details>

## 4. Validate an editor verification report

<details>
<summary>Recorded Bash command and stdout</summary>
<pre><code>uv run --project ../biome-game-engine-core-mcp --locked python ../biome-game-engine-core-mcp/docs/gallery-example.py verify</code></pre>
<pre><code>Compiler: idle
Reference scan: 1 missing, 2 errors (active scene)</code></pre>
</details>

## 5. Distinguish unavailable and idle compile states

<details>
<summary>Recorded Bash command and stdout</summary>
<pre><code>uv run --project ../biome-game-engine-core-mcp --locked python ../biome-game-engine-core-mcp/docs/gallery-example.py compile</code></pre>
<pre><code>No compiler observation: unavailable
Observed idle compiler: idle</code></pre>
</details>
